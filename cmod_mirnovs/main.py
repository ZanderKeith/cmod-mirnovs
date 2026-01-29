import os

from loguru import logger

from disruption_py.settings import RetrievalSettings

from cmod_mirnovs.cmod import (
    retrieve_dataset,
    MIN_SHOT,
    MAX_SHOT,
    IP_MAX,
    PULSE_LENGTH,
    SUMMARY_TABLE,
)
from cmod_mirnovs.dispy_utils import get_shotlist_from_sql


class Main:
    def __init__(
        self,
        min_shot: int = MIN_SHOT,
        max_shot: int = MAX_SHOT,
        max_num_shots: int = None,
        ip_max: float = IP_MAX,
        pulse_length: float = PULSE_LENGTH,
        ds_dir: str = "./output",
        ds_name: str = "cmod_mirnovs",
        clean: bool = False,
    ):
        self.min_shot = min_shot
        self.max_shot = max_shot
        self.max_num_shots = max_num_shots
        self.ip_max = ip_max
        self.pulse_length = pulse_length
        self.ds_dir = ds_dir
        self.ds_name = ds_name

        if clean:
            ds_path = os.path.join(self.ds_dir, f"{self.ds_name}.nc")
            if os.path.exists(ds_path):
                os.remove(ds_path)
                logger.info("Removed existing dataset at {ds_path}", ds_path=ds_path)

        logger.info(
            "Initialized with min_shot={min_shot}, max_shot={max_shot}, max_num_shots={max_num_shots}, ip_max={ip_max}, pulse_length={pulse_length}, ds_dir='{ds_dir}', ds_name='{ds_name}'",
            min_shot=min_shot,
            max_shot=max_shot,
            max_num_shots=max_num_shots,
            ip_max=ip_max,
            pulse_length=pulse_length,
            ds_dir=ds_dir,
            ds_name=ds_name,
        )

    def _execute(self, retrieval_settings: RetrievalSettings):
        if os.path.exists(os.path.join(self.ds_dir, f"{self.ds_name}.nc")):
            logger.warning(
                "Dataset {ds_name}.nc already exists in {ds_dir}, skipping retrieval",
                ds_name=self.ds_name,
                ds_dir=self.ds_dir,
            )
            return
        os.makedirs(self.ds_dir, exist_ok=True)

        shotlist = get_shotlist_from_sql(
            SUMMARY_TABLE, self.ip_max, self.pulse_length, self.min_shot, self.max_shot
        )
        logger.info("Retrieved shotlist of length {length}", length=len(shotlist))
        if self.max_num_shots is not None:
            shotlist = shotlist[: self.max_num_shots]
            logger.info(
                f"Truncated shotlist to {self.max_num_shots}",
            )

        retrieve_dataset(
            retrieval_settings=retrieval_settings,
            shotlist=shotlist,
            ds_dir=self.ds_dir,
            ds_name=self.ds_name,
        )

    def fft_1kHz(self):
        retrieval_settings = RetrievalSettings(
            run_methods=["get_all_mirnov_ffts"],
            time_setting="tmdb",
            only_requested_columns=False,
        )
        logger.info("Initializing FFT 1kHz retrieval")
        self._execute(retrieval_settings)

    def fft_10kHz(self):
        retrieval_settings = RetrievalSettings(
            run_methods=["get_all_mirnov_ffts"],
            time_setting="mirnov",
            only_requested_columns=False,
        )
        logger.info("Initializing FFT 10kHz retrieval")
        self._execute(retrieval_settings)

    def jacob_ip(self):
        retrieval_settings = RetrievalSettings(
            run_columns=["ip", "p_oh"],
            time_setting="tmdb",
            only_requested_columns=False,
        )
        logger.info("Initializing Jacob IP retrieval")
        self._execute(retrieval_settings)


if __name__ == "__main__":
    # fire.Fire(Main)
    main = Main(
        max_num_shots=1,
        clean=True,
    )
    main.jacob_ip()
    pass
