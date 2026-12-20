# Native Occurrence Contract to build real_native_pairs.jsonl

This is the *document template*, neither the actual trace nor the sample that should be supplied by manually filling the numbers as evidence.

Input CLI: `--native-events /path/to/native_property_events.jsonl`. Each line is an independent JSON object with one of two forms:

```json
{
  "kind": "sample",
  "sample": {
    "values": {
      "dt": "REAL_PLANT_DT", "pn": "NED_m", "pe": "NED_m", "pd": "NED_m",
      "vn": "NED_m_s", "ve": "NED_m_s", "vd": "NED_m_s",
      "qw": "BODY_TO_NED_qw", "qx": "BODY_TO_NED_qx", "qy": "BODY_TO_NED_qy", "qz": "BODY_TO_NED_qz",
      "p_rate": "FRD_rad_s", "q_rate": "FRD_rad_s", "r_rate": "FRD_rad_s",
      "omega_left": "NATIVE_rad_s", "omega_right": "NATIVE_rad_s",
      "soc": "REAL_SOC", "left_motor_cmd": "POST_MIXER_norm", "right_motor_cmd": "POST_MIXER_norm",
      "left_elevon_rad": "POST_MIXER_rad", "right_elevon_rad": "POST_MIXER_rad",
      "wind_n": "NED_m_s", "wind_e": "NED_m_s", "wind_d": "NED_m_s",
      "air_density": "kg_per_m3"
    },
    "transaction_id": "ACTUAL_COMMAND_TRANSACTION_ID", "snapshot_id": "ACTUAL_SNAPSHOT_ID",
    "controller_identity": "SOURCE_AND_EFFECTIVE_PARAMS_SHA_OR_TAG", "model_identity": "NATIVE_PLANT_SOURCE_BINARY_ID",
    "forcing_identity": "ACTUAL_FORCING_ID", "mode": "QHOVER_OR_OTHER_VALID_MODE",
    "actuator_source": "jsbsim_actuator_property", "motor_state_source": "jsbsim_property",
    "plant_time_s": "SAMPLE_TIME", "actuator_timestamp_s": "POST_MIXER_CAPTURE_TIME",
    "motor_state_timestamp_s": "NATIVE_MOTOR_CAPTURE_TIME",
    "motor_state_uncertainty_rad_s": 0.0, "ground_supported": false
  },
  "evidence": {
    "source_file": "/absolute/path/to/native_export.log",
    "source_sha256": "REAL_SHA256_OF_THAT_FILE",
    "producer": "MERGED_NATIVE_FCU_JSBSIM_LOG",
    "time_domain": "JSBSIM_PLANT_SECONDS",
    "signal_map": {
      "left_motor_cmd": {"native_signal": "REAL_FCU_OR_JSBSIM_PROPERTY", "unit": "1"},
      "right_motor_cmd": {"native_signal": "REAL_FCU_OR_JSBSIM_PROPERTY", "unit": "1"},
      "left_elevon_rad": {"native_signal": "REAL_FCU_OR_JSBSIM_PROPERTY", "unit": "rad"},
      "right_elevon_rad": {"native_signal": "REAL_FCU_OR_JSBSIM_PROPERTY", "unit": "rad"},
      "omega_left": {"native_signal": "INDEPENDENT_NATIVE_MOTOR_ANGULAR_SPEED_PROPERTY", "unit": "rad/s"},
      "omega_right": {"native_signal": "INDEPENDENT_NATIVE_MOTOR_ANGULAR_SPEED_PROPERTY", "unit": "rad/s"}
    }
  }
}
```

```json
{
  "kind": "observation",
  "observation": {
    "transaction_id": "SAME_REAL_TRANSACTION_ID", "snapshot_id": "SAME_REAL_SNAPSHOT_ID",
    "controller_identity": "SAME_EFFECTIVE_CONTROLLER_ID", "model_identity": "SAME_NATIVE_PLANT_ID",
    "plant_time_s": "SAMPLE_TIME_PLUS_DT",
    "motor_state_source": "jsbsim_property",
    "vn": "NED_m_s", "ve": "NED_m_s", "vd": "NED_m_s",
    "omega_left": "NATIVE_rad_s", "omega_right": "NATIVE_rad_s"
  },
  "evidence": {
    "source_file": "/absolute/path/to/native_export.log",
    "source_sha256": "REAL_SHA256_OF_THAT_FILE",
    "producer": "NATIVE_JSBSIM_PROPERTY_LOG",
    "time_domain": "JSBSIM_PLANT_SECONDS",
    "velocity_frame": "NED",
    "signal_map": {
      "vn": {"native_signal": "REAL_NATIVE_NED_VN_PROPERTY", "unit": "m/s"},
      "ve": {"native_signal": "REAL_NATIVE_NED_VE_PROPERTY", "unit": "m/s"},
      "vd": {"native_signal": "REAL_NATIVE_NED_VD_PROPERTY", "unit": "m/s"},
      "omega_left": {"native_signal": "INDEPENDENT_NATIVE_MOTOR_SPEED_PROPERTY", "unit": "rad/s"},
      "omega_right": {"native_signal": "INDEPENDENT_NATIVE_MOTOR_SPEED_PROPERTY", "unit": "rad/s"}
    }
  }
}
```

**All placeholders must be replaced by the real issuer with a real number and ID.** The source file must be actually existing and its digit should be equal to the content. Only the real instrumental property names are acceptable. Compiler/source hash, mode, and parameter identity should not be assumed to be compatible from the flag; be verified on the site.

For a transaction, sample and observation must be recorded with the same snapshot ID and identity, observation is exactly after dt with maximum error 0.005 seconds, and row times are bullish. A minimum of even 3 is required.

**Unauthorised sources:** Build omega from PWM, stick, throttle or WingMPET prediction output; build dummy transaction after measurement; attribute raw MAVLink UDP to native motor property without instrumentation; use GPS truth as state navigation MESA.

The output of the assembler is always a *unverified paired capture* file; the verifier also only announces metric limited to these same instances and does not validate the flight.
