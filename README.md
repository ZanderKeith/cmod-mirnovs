# cmod-mirnovs
A quick script using disruption-py that pulls a lot of Mirnov data from C-Mod

# Usage

`uv run cmod_mirnovs/main.py 1kHz_FFT`

`uv run cmod_mirnovs/main.py 10kHz_FFT`

The primary difference between the 1 kHz and 10 kHz timebases is measurement independence. I am using 1 kHz frequency bins on the y axis of the spectrogram, which requires a 1 ms sampling window. This means for a 1 kHz FFT timebase (1 ms time slice width) there is no overlapping information between time slices. For a 10 kHz FFT timebase (0.1 ms time slice width) there is some information from previous timesteps in each measurement.

There are also some arguments which can be passed in like so:

`uv run cmod_mirnovs/main.py 1kHz_FFT --min_shot=1105000000 --max_shot=1160930043 --max_num_shots=100 --ip_max=100e3 --pulse_length=0.1 --ds_dir=./output --ds_name=cmod_mirnovs`

- `min_shot` and `max_shot` set the shot range that will be queried.
- `max_num_shots` will limit the total number of shots in the dataset
- `ip_max` threshold that maximum plasma current must exceed for the shot to be considered (ensure the shot has a strong plasma current)
- `pulse_length` threshold that the shot must exist for (ensure the shot runs longer than this time)
- `ds_dir` working directory for data retrieval
- `ds_name` name of the produced dataset file
