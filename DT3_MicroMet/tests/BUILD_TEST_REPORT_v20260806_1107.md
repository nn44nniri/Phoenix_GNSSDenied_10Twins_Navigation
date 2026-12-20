# Build Report and Exam Version 20260806_1107

## Target
Prevent stalling along with traceback in `estimate_climate.py` when the request time is outside the offline prediction file interval.

## Changes
- Definition of `CLIMATE_TIME_OUTSIDE_FORECAST_RANGE` error code in `python/climate_errors.py`.
- Definition of internal `ForecastTimeOutOfRangeError` exception in `python/climate_io.py`.
- Convert internal exception to structured JSON output in `python/estimate_climate.py`.
- Maintain non-zero `2` exit code for error detection in shell and automated systems.
- Record the beginning and end times of the forecast and all source points involved in the `details` segment.

## Exam Out of Range
Time of request:

```text
2026-08-04T17:00:00
```

Open the test file:

```text
2026-08-06T10:00:00 to 2026-08-07T09:00:00
```

The result:
- Traceback was not generated.
- A valid JSON was generated.
- Error code: `CLIMATE_TIME_OUTSIDE_FORECAST_RANGE`
- Process Exit Code: `2`

The output sample has been saved in the following file:

```text
tests/estimate_time_out_of_range_v1107.json
```

## Valid time test
The `2026-08-06T17:00:00` time was successfully processed, five prediction sources were read and the FMU output was generated.

Valid Output Sample:

```text
tests/estimate_time_valid_v1107.json
```
