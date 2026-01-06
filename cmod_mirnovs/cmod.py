import os
import gc
import numpy as np
import xarray as xr
from disruption_py.machine.tokamak import Tokamak
from disruption_py.settings import RetrievalSettings
from disruption_py.workflow import get_shots_data
from cmod_mirnovs.dispy_utils import get_shotlist_from_sql
from loguru import logger

SUMMARY_TABLE = "summary"
IP_MAX = 100e3  # [A]
PULSE_LENGTH = 0.1  # [s]
MIN_SHOT = 1105000000  # Magnetic diagnostics changed around here
MAX_SHOT = 1160930043  # Final C-Mod shot

# Obtained from disruption-efit
cmod_general_list = get_shotlist_from_sql(
    SUMMARY_TABLE, IP_MAX, PULSE_LENGTH, MIN_SHOT, MAX_SHOT
)


def retrieve_dataset(
    retrieval_settings: RetrievalSettings,
    shotlist: list[int],
    ds_dir: str,
    ds_name: str,
):
    # If many shots are requested need to do this in chunks to avoid memory issues
    if len(shotlist) <= os.cpu_count():
        shotlist_chunked = [np.array(shotlist)]
    else:
        shotlist_chunked = np.array_split(
            shotlist, int(np.ceil(len(shotlist) / os.cpu_count()))
        )

    for chunk in shotlist_chunked:
        chunk_filename = os.path.join(ds_dir, f"{ds_name}_{chunk[0]}_{chunk[-1]}.nc")
        if os.path.exists(chunk_filename):
            continue

        dispy_ds = get_shots_data(
            tokamak=Tokamak.CMOD,
            shotlist_setting=chunk,
            retrieval_settings=retrieval_settings,
            output_setting="dataset",
            num_processes=min(chunk.size, os.cpu_count()),
        )
        dispy_ds.to_netcdf(chunk_filename)

        gc.collect()

    # Combine chunks into a single dataset
    chunk_files = [
        os.path.join(ds_dir, f"{ds_name}_{chunk[0]}_{chunk[-1]}.nc")
        for chunk in shotlist_chunked
    ]
    chunk_datasets = []
    for chunk_file in chunk_files:
        chunk_datasets.append(xr.open_dataset(chunk_file))

    combined_ds = xr.concat(chunk_datasets, dim="idx")
    combined_ds.to_netcdf(os.path.join(ds_dir, f"{ds_name}.nc"))

    logger.info(
        "Saved combined dataset to {ds_path}",
        ds_path=os.path.join(ds_dir, f"{ds_name}.nc"),
    )

    # Close all chunk datasets and remove chunk files
    for chunk_ds, chunk_file in zip(chunk_datasets, chunk_files):
        chunk_ds.close()
        os.remove(chunk_file)

    logger.info("Cleaned up chunk files")
