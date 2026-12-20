# TDOC Contract Matrix ↔ Layer6 — R1.03

**Contract Registration: PASS; Compatibility of current API signatures: PASS.**

This document records the status quo and consumer need separately. Live values have not been measured; this is not the result of a run or flight permit.

## Real Methods and Signatures

| Method | The Real Signature | TDOC requirement | Unit / Frame | Time and Transaction | Result / Responsible Step |
|---|---|---|---|---|---|
| `__init__` | `__init__(self, endpoint: str='127.0.0.1:14661', *, timeout: float=2.0, gui_endpoint: str='127.0.0.1:14660', start_if_needed: bool=False, flightstack_dir: str \| None=None, terminal: str \| None=None, startup_check: float=3.0, lifecycle_debug: bool=False, startup_timeout: float=20.0)` | Build Client with endpoint and lifecycle options; this audit does not make it | UDP 14661 intake and 14660 GUI; does not have frame | timeout/startup_* seconds; start_if_need=False in TDOC; tx does not have | CALL_SHAPE_COMPATIBLE; R6.05 |
| `submit` | `submit(self, packet: Mapping[str, Any], *, timeout: float \| None=None) -> Layer6Ack` | Send complete package after FINAL and current verifier; Get Layer6Ack | u_cmd=[a,e,t,r] normalized; pilot-domain | timeout seconds; ack.transaction_id should equal closed tx | CALL_SHAPE_COMPATIBLE; R6/R7 |
| `cancel` | `cancel(self, *, transaction_id=None, reason='TDOC_HOLD', timeout=None) -> Layer6Ack` | Cancel the same transaction in the service and GUI; the necessary signature is extracted from the call site | tx does not have an opaque; unit and frame identifier | transaction_id/reason keywords; None resolves service target; ok/raw.cancelled true only after service stop + matching GUI fence ACK; empty target reports cancelled=false | CALL_SHAPE_COMPATIBLE; R6.01/R6.02 |
| `gui_status` | `gui_status(self, timeout: float=0.8, *, include_imu_samples: bool=False) -> Mapping[str, Any] \| None` | State Mapping or None; TDOC sends include_imu_samples | Unit/frame of each channel in the status table | timeout seconds; history with source time; polling is not equivalent to new instance | CALL_SHAPE_COMPATIBLE; R5.04 implemented; R5.05/R5.06 remain |
| `ensure_mavlink` | `ensure_mavlink(self, timeout: float=12.0) -> Mapping[str, Any]` | Request GUI connection and wait for mavlink_connected | Connectivity; No reference navigation | timeout seconds; heartbeat is merely connecting | CALL_SHAPE_COMPATIBLE; R6.05 |
| `wait_fcu_ready` | `wait_fcu_ready(self, timeout: float=20.0, stable_samples: int=3) -> Mapping[str, Any]` | Waiting for stable mode and known FCU and ARMED ID | There is no frame and bool. | timeout seconds and stable_samples sample count; this method does not prove full freshness | CALL_SHAPE_COMPATIBLE; R5/R6.05 |
| `build_layer7_input` | `build_layer7_input(self, layer5_packet: Mapping[str, Any], *, ack: Layer6Ack \| None=None, status: Mapping[str, Any] \| None=None, prediction_evidence: Any=None, network_snapshot: Any=None) -> Mapping[str, Any]` | Build Layer7Input and pass PredictionEvidence and the original NetworkSnapshot | pilot and physical telemetry with separate domain; no L3/L4 forgery | tx of ack or package; current timestamp is wall build time, not observation time | CALL_SHAPE_COMPATIBLE; R8.01 |
| `stack_responding` | `stack_responding(self, timeout: float=0.4) -> bool` | existence of GUI response; not flight readiness | Bool; does not have a frame | timeout seconds; tx does not have | CALL_SHAPE_COMPATIBLE; R6.05 |
| `ensure_stack_started` | `ensure_stack_started(self, timeout: float=20.0) -> Mapping[str, Any]` | Reuse existing answer or start and expect a response | Mapping GUI status | timeout seconds and monotonic for waiting; owner stack on TDOC | CALL_SHAPE_COMPATIBLE; R6.05 |
| `stop_stack` | `stop_stack(self, *, verbose: bool \| None=None) -> Mapping[str, Any]` | Stop stack belonging to TDOC when closing | Lifecycle has no frame | tx does not have; not cancel can cause errors before stop | CALL_SHAPE_COMPATIBLE; R6.05 |
| `close` | `close(self) -> None` | Close client sockets; does not stop the stack itself | Transport resources; frame does not have | No tx or command execution deadline; not equivalent to latch override | CALL_SHAPE_COMPATIBLE; R6.05 |
| `segment_status` | `segment_status(self, *, transaction_id, command_instance_id, timeout=0.8)` | Read bounded local closure proof; no environment or flight readiness | FCU_BOOT seconds intervals, no exact clock point | transaction_id + command_instance_id + request_id + peer; finite timeout seconds | CALL_SHAPE_COMPATIBLE; R6.03 |
| `native_session_status` | `native_session_status(self)` | Read exact local owned session and required native process roles; not flight readiness | PID/start_ticks/uid + native session UUID; monotonic seconds, no navigation frame | local current process snapshot; no transaction release | CALL_SHAPE_COMPATIBLE; R6.05 |

CALL_SHAPE_COMPATABLE only means accepting current recall arguments; it does not validate execution behavior, data quality, and safety.

## The exact location of all TDOC calls

| Method | Call / Line | Expected phrase of the consumer | Result |
|---|---|---|---|
| `__init__` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:154` | `module.Layer6Client(endpoint=self._option('endpoint', '127.0.0.1:14661'), gui_endpoint=self._option('gui_endpoint', '127.0.0.1:14660'), timeout=float(self._option('execution_confirmation_timeout_s', 2.0)), start_if_needed=False, flightstack_dir=str(self.config.path_value('TDDT_LAYER6_ROOT') / 'FlightStack'), startup_timeout=float(self._option('startup_timeout_s', 30.0)))` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `submit` | `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:55` | `self.client.submit(packet, timeout=budget)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `submit` | `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:124` | `self.client.submit(packet, timeout=budget)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `cancel` | `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:26` | `self.client.cancel(transaction_id=transaction_id, reason=reason)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `gui_status` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:231` | `client.gui_status(timeout=0.2)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `gui_status` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:244` | `client.gui_status(timeout=0.2)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `gui_status` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:433` | `self._get_client().gui_status(timeout=0.1, include_imu_samples=include_imu_samples)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `gui_status` | `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:60` | `self.client.gui_status(timeout=min(0.03, max(0.001, end - time.monotonic())))` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `ensure_mavlink` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:216` | `client.ensure_mavlink(timeout=float(self._option('startup_timeout_s', 30.0)))` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `wait_fcu_ready` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:219` | `client.wait_fcu_ready(timeout=float(self._option('startup_timeout_s', 30.0)))` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `build_layer7_input` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:536` | `self._get_client().build_layer7_input(packet, status=status, ack=ack)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `build_layer7_input` | `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:85` | `self.client.build_layer7_input(packet, status=status, ack=ack, prediction_evidence=prediction_evidence, network_snapshot=network_snapshot)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `build_layer7_input` | `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:147` | `self.client.build_layer7_input(packet, status=status, ack=ack, prediction_evidence=prediction_evidence, network_snapshot=network_snapshot)` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `stack_responding` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:211` | `client.stack_responding()` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `ensure_stack_started` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:212` | `client.ensure_stack_started(timeout=float(self._option('startup_timeout_s', 30.0)))` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `stop_stack` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:299` | `self._client.stop_stack()` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `stop_stack` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:357` | `self._client.stop_stack()` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `close` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:361` | `self._client.close()` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `segment_status` | `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:130` | `self.client.segment_status(transaction_id=tx, command_instance_id=instance, timeout=min(0.03, max(0.001, end - time.monotonic())))` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |
| `native_session_status` | `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:269` | `client.native_session_status()` | CALL_SHAPE_COMPATIBLE: argument binding only; semantics not validated |

## Status contract

Publishing a key does not prove its value, valid or fresh. The absence of a key is not compensated for by zero/identity or truth.

| the status field | Unit/frame and requirement | Time / Newness / Transaction | Current Release | Responsible Step |
|---|---|---|---|---|
| `type` | string=status; no frame; GUI message type; not schema version | Version and request correlation are required. | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `mavlink_connected` | bool; no frame; existence of master in GUI; equivalent to heartbeat not fresh | Freshness should be checked separately | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `mavlink_endpoint` | string; No frame; Provenance GUI connection | Lack of source time | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R6.05 |
| `target_system` | MAVLink correct identifier; greater than zero in readiness | Real and fresh heartbeat is necessary | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R6.05 |
| `target_component` | The correct MAVLink identifier; component identity; is not navigation data | Provenance Connection | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R6.05 |
| `mode` | string; QHOVER/FBWA/QSTABILIZE/QLOITER; FCU actual mode; decision mode must adapt to | HEARTBEAT and after submission; requested mode is not evidence | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5/R6 |
| `armed` | bool or unavailable; actual FCU status; true for positive throttle and ARM | heartbeat fresh and post-command; connection not ARM license | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5/R6 |
| `throttle` | [0,1]; pilot-domain GUI; GUI interface state; not engine measurement | GUI time; alone does not verify execution | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R6 |
| `landed_state` | enum; ON_GROUND/IN_AIR/TAKEOFF/LANDING/UNDEFINED; EXTENDED_SYS_STATE; Uncertain state be explicit | Fresh witness calls; airborne vetoes reported fallback | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R3/R6 |
| `groundspeed_m_s` | m/s; ground speed size; VFR_HUD; ground control reference, not MESA observation | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `relative_altitude_m` | m; relative to FCU origin; not equivalent to AGL; GLOBAL_POSITION_INT.relative_alt/1000 | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `vertical_speed_m_s` | m/s; climb positive to high; VFR_HUD.climb; be dissociated with positive velocity_d | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `airspeed_m_s` | m/s; quantity of airspeed, not vector NED; VFR_HUD; SI unit | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `heading_deg` | deg; displayed heading FCU; VFR_HUD; not the same as radian yaw | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `latitude_deg` | deg; WGS84; GLOBAL_POSITION_INT.lat/1e7; validation/bootstrap approved, not injection navigation | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `longitude_deg` | deg; WGS84; GLOBAL_POSITION_INT.lon/1e7; validation/bootstrap approved | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `altitude_msl_m` | m; MSL; GLOBAL_POSITION_INT.alt/1000; separate from relative and AGL | Requires valid age; source_time if present and receipt monotonic are published in telemetry_metadata | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `last_statustext` | string; diagnostic; FCU text; decision or approval not | time and current tx does not accompany it | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `last_command_ack` | correct command/result MAVLink; ACK command FCU; no ack intake and no execution | TDDT transaction does not exist in this ACK | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `attitude` | rad/rad/s; Hamilton quaternion BODY_FRD_TO_NED; Euler derived only from that quaternion; real ATTITUDE_QUATERNION; separate display_attitude carries the VTOL display Euler; no Euler fallback | ATTITUDE_QUATERNION is required for TDOC active condition; VTOL view is disaggregated with body | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01/R5.03 |
| `battery` | V, A, percentage [0,100]; SYS_STATUS; remaining_percent valid is necessary; missing to None | fresh SYS_STATUS up to 0.5s ingress; full health separate | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5 |
| `servo_output_raw` | μs; FCU output-domain servoN_raw channels; PWM observed FCU output; not direct angle measurement or RPM | Fresh SERVO_OUTPUT_RAW; Conversion with versioned parameter FCU | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5/R7 |
| `applied_pilot_command` | [a,e,t,r] Normal; pilot-domain after GUI gain/quantization; actual encoded MANUAL_CONTROL axes after GUI scaling/rounding; transport write evidence, not measured surface/RPM | No tx/first-send in current producer; 0.0011 matching in TDOC | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05/R7 |
| `telemetry_buffer_samples` | count; deque bound 4096; only the number of records; actual history cannot be extracted from this number | internal record timestamp_monotonic received; time_boot_ms not kept | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.02 |
| `telemetry_latest_types` | list[str]; no frame; only the names of messages; presence of name does not prove quality or novelty | Each channel’s source time is required. | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.02 |
| `digital_pilot_active` | bool; GUI virtual_state; enabled GUI state; not equivalent to service latch or execution permission | ttl GUI of monotonic; no adequate correlation | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R6 |
| `timestamp_monotonic` | s; monotonic host GUI; build status time; not telemetry source time | Only the clock domain; does not place plant_time_s | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R4.04/R5.05 |
| `schema` | string versioned; need version status; exact schema name must be stabilized in R5.04 | The current schema has no version key | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `telemetry_age_s` | map[message → s]; HEARTBEAT ≤2s; ATTITUDE/VFR_HUD/GLOBAL_POSITION_INT/QUATERNION ≤0.2s in current config | finite and non-negative values; config limits are separated by fallback adapter | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.03 |
| `telemetry_received_monotonic` | map[message → s]; monotonic host; ATTITUDE and SERVO_OUTPUT_RAW after first-send | Both timestamps ≥ command_first_sent_monotonic | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05 |
| `plant_time_s` | s; FCU time_boot_ms/1000 required; plant clock with epoch/reset specified; no wall/monotonic fallback allowed | does not exist in the current producer; continuity and reset must be validated | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R4.04/R5.05 |
| `velocity_n_m_s` | m/s; NED north; GLOBAL_POSITION_INT.vx/100 Required; Not decoded at all | same source time and freshness of message; reference validation not observation of MESA | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01/R5.03 |
| `velocity_e_m_s` | m/s; NED east; GLOBAL_POSITION_INT.vy/100 Required; Not currently decoded | the source time of the message. | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01/R5.03 |
| `velocity_d_m_s` | m/s; NED down positive; GLOBAL_POSITION_INT.vz/100 required; not currently decoded | Not to be replaced by VFR_HUD.climb | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01/R5.03 |
| `imu` | accel m/s2; gyro rad/s; BODY_FRD; six channel finish, frame=BODY_FRD, source=MAVLink/SCALED_IMU and plant_time_s | SCALED_IMU age ≤0.15s; mg to m/s2 with standard g and mrad/s to rad/s at R5 | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01/R5.03 |
| `imu_samples` | SI/BODY_FRD; bounded latest 64 actual SCALED_IMU samples; history real, bounded and has source/frame/plant_time_s each instance | original time_boot_ms/plant_time_s, sequence and wire hash; include_imu_samples controls inclusion; oldest/newest/truncation explicit | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.02/R5.06 |
| `ekf_status` | correct flags; no frame; EKF_STATUS_REPORT; mask necessary 1+2+4+16+32; flag 1024 failed | age SYS_STATUS and EKF_STATUS_REPORT both ≤0.5s | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01 |
| `fcu_health` | correct bitmask; no frame; SYS_STATUS sensors_present and sensors_health; PREARM_CHECK mask 268435456 | Explicit health; SYS_STATUS battery won't take the place of sensor-health | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01 |
| `environment_contract` | binding_id and forcing SHA and ok; version/time; match binding and forcing with accepted contract | 0≤monotonic-now - updated_monotonic≤1s; actual readback apply forcing | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R4.01-R4.05 |
| `applied_transaction_id` | opaque ID; no frame; actual verified MANUAL_CONTROL socket write, matching command/instance/GUI activation; no polling or intake ACK substitution | fixed for the same latch; ACK intake is not its place | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05 |
| `manual_sent_monotonic` | s; monotonic host; actual verified MANUAL_CONTROL socket write, matching command/instance/GUI activation; no polling or intake ACK substitution | The basis for the first-send comparison; does not make its absence 0 the actual evidence placement | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05 |
| `command_first_sent_monotonic` | s; monotonic host; actual verified MANUAL_CONTROL socket write, matching command/instance/GUI activation; no polling or intake ACK substitution | greater than the previous manual_sent_monotonic; post-sample should be after | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05 |
| `command_first_sent_plant_time_s` | s; same domain plant_time_s; exact point remains null; verified pre-send/ordered-barrier source boundaries exposed separately; no approximate anchor published as exact send time | post - sent must be in [segment, segment+0.05s] and sent≥pre-plant | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05 producer bounds; R6.03/R8 temporal segment consumption |
| `telemetry_channels` | raw native units retained; separate contract normalized SI/BODY_FRD or BODY_FRD_TO_NED, actuator-channel/health domains explicit; versioned status carries compact source/hash/availability summaries; full raw samples and normalized contracts remain in public telemetry_history | local monotonic domain plus receipt/source-progress freshness; absolute capture age and network latency unverified; health source time remains null; history R5.02 exposes parallel sample_contracts | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.01/R5.02/R5.03 implemented; R5.04/R5.05/R5.06 remain open |
| `schema_version` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `request_id` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `ok` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `reason` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `session_id` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `monotonic_domain_id` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `display_attitude` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `imu_history` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `telemetry_metadata` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `plant_time_source` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `flight_ready` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `status_quality` | status/schema metadata; clock domain or observation source explicitly labelled; R5.04 versioned producer field; unavailable data remains null/empty; no flight release | request_id correlates only this read; source times and monotonic receipt are distinct; execution correlation unavailable | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.04 |
| `command_first_sent_plant_time_bounds` | host monotonic send completion; FCU_BOOT source-time interval, never an exact interpolated clock; R5.05 scoped transport correlation; bounded witnesses; unsupported ordering or missing data remains unavailable | transaction/command instance/GUI activation/session and wire hash; ordered TIMESYNC echo barrier; post source timestamp and receipt | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05; R6.03/R8 consume timing uncertainty |
| `command_correlation` | host monotonic send completion; FCU_BOOT source-time interval, never an exact interpolated clock; R5.05 scoped transport correlation; bounded witnesses; unsupported ordering or missing data remains unavailable | transaction/command instance/GUI activation/session and wire hash; ordered TIMESYNC echo barrier; post source timestamp and receipt | PUBLISHED_KEY_VALUES_MAY_BE_UNAVAILABLE | R5.05; R6.03/R8 consume timing uncertainty |

## Decision and Evidence Package

| ID | Contract required | Existing Behavior / Limitation | Responsible |
|---|---|---|---|
| `D_exec` | u_cmd=[aileron,levator,throttle,rudder]; ranges [-1,1],[-1,1],[-0,1],[-1,1]; C_exec and S_safe and times; nu/provenance/confidence and targets to be maintained | envelope takes the four commands to the GUI roll/pitch/throttle/yaw; A_target/nu/provenance are not the actuator execution proof and there is no full version enforcement in validate | R7.05/R7.07 |
| `aliases` | In TDOC, command →u_cmd, execution_constraints →C_exec, safety_policy →S_safe, apply_time →tau_apply and deadline_time →tau_deadline; conflict to be rejected | Normalizes only in adapter; the public client does not normalize these five aliases by itself; envelope only accepts first_move as well | R1.03/R7 |
| `safety_authority` | FINAL Current, readiness and verifier independent native and psf/rta explicit for Online; direct_pwm=false | TDOC has strict gateways; independent client/service does not prove FINAL/provider, and validate only checks the current security gateways; demo gates are not proof | R7.06/R7.07 |
| `mode_discrete` | QHOVER/FBWA/QSTABILIZE/QLOITER; ARM/DISARM/THROTTLE_ZERO/NEUTRAL_ATTITUDE; LEADER5 Authorized Decision | The executor sends the mode/action to the GUI; the request with the observed mode/armed should be matching; MANUAL_CONTROL axes x=pitch,y=roll,z=throttle,r=yaw | R6/R7 |
| `pilot_transform` | pilot-domain normal to GUI; gain, clamp, round and order axes are part of the binding model | The GUI multiplies axis by max_* and quantizes in 1000; the current config has all three maxes 1.0; applied_pilot_command is after this transformation | R3/R7.01-R7.05 |
| `Layer7Input` | transaction_id/version/ExecutionEvidence/PredictionEvidence/NetworkSnapshot/DecisionTrace from the same cycle | current builder version=layer7-input-v1; L3/L4 passes caller data and does not forge; absent to None; build object proof not executed | R8.01 |
| `ExecutionEvidence` | pilot requested and applied with identical domain; physical feedback isolated and has provenance; actual observation time | The feedback gives u_applied pilot; servo_output_raw is in the actuator_observed; wind and health unavailable; timestamp is time to build wall; adapter wants tx/plant evidence added | R5/R8.01 |
| `feedback_doc_discrepancy` | Layer7 documentary example showing u_applied as physical actor should not be mixed with pilot-domain execution | Releases the current code pilot→pilot; the estimated value of the FCU PWM is not a direct measurement of angle/RPM; residual coordination is required at R8 | R8.01/R8.02 |

## Times and cadence

| ID | Contract required | Existing Behavior / Limitation | Responsible |
|---|---|---|---|
| `TDOC_fast_window` | fast_dt_s=1.0s is the current TDOC window; with 30Hz transmit, the control target 10Hz and segment=0.1s are not assumed to be one; p99 requires at least 1000 the confirmed execution instance | These values are present in config; window mapping and rate/latency realization still need to be measured in R8.04 with trace; no live p99 measured in R1.03 | R8.04 |
| `wall_epoch` | tau_apply and tau_deadline Unix wall seconds; finite and deadline values >apply | TDOC checks; validate Layer6 is now=time.time and checks packet deadline; mission/plant time This clock is not | R4.04/R6.03 |
| `host_monotonic` | Timeout, Receive, First-Send, and TTL must have a known monotonic domain | per-message receipt and domain exposed; response timestamp never replaces observation time; execution first-send fields remain null for R5.05 | R4.04/R5.05 |
| `plant_segment` | segment=0.1s in plant; actual=post-first_sent; acceptance up to segment+0.05; sent≥pre | Producer supplies verified observed send-time bounds; exact first-send plant scalar remains null; existing Bridge exact-point gate rejects unavailable scalar until R6.03/R8 consume uncertainty | R5.05/R6.01/R6.03 |
| `cadence` | 10Hz control target and segment 0.1s with 30Hz transmit independent; p99 only with approved sample size | config send 30Hz; tick TTL=max(0.15,3/rate); GUI update_hz=30; these values do not fix achieving deadline or p99 | R6.03/R8.04 |
| `freshness` | fallback adapter telemetry=2s and heartbeat=2s; real telemetry config=0.2s, IMU=0.15s; health=0.5s; forcing=1s | per-channel receipt/source-progress age and metadata now published; absolute capture age/latency unverified; invalid clocks yield unavailable age; R5.06 integrated acceptance pending | R5.03/R5.06 |

## Correlation and cancellation

| ID | Contract required | Existing Behavior / Limitation | Responsible |
|---|---|---|---|
| `identity` | outer tx=tx closed=ACK intake=applied_transaction_id; candidate with identical verified decision | R5.05: Client assigns missing external tx before send, rejects conflicting IDs, matches ACK peer/tx/intake_request_id; service ACK command_instance_id must match actual GUI generation, which binds MANUAL_CONTROL OS writes and wire bytes | R5.05/R6/R8.01 |
| `cancel_contract` | cancel(transaction_id=...,reason=...) should close only the same latch; result.ok=true and result.raw.cancelled=true | R6.01: targeted transaction/instance -> service latch stop -> GUI replay fence/ACK; cancelled=true only with matching GUI confirmation. None snapshots service target; no target gives cancelled=false. No FCU stabilization claim. | R6.01/R6.02 |
| `post_command` | fresh sample and corresponding tx, first-send, ATTITUDE/SERVO received≥first-send and pilot error≤0.0011; mode/armed | R6.03 canonical bridge consumes verified start/close plant intervals and fresh post-closure snapshots; no exact scalar/full horizon/physical HOLD inferred | R6.03/R8.01 |
| `status_request` | The status and history response must be connected to the request and the payload area; the receipt time is not the place of the source time. | R5.02/R5.04: status/history responses match request_id/peer/schema and bounded payload; source clocks remain separate | R5.02/R5.04 |
| `lifecycle` | TDOC created session/stack owner; cancel must be real and close is not equivalent to stop | reset_online_session wants to cancel first; the cancel error can skip stop_owned_stack, but finally close; it is not executed in this step | R6.05 |

## Life cycle status

| ID | Contract required | Existing Behavior / Limitation | Responsible |
|---|---|---|---|
| `PACKAGE_API` | preflight for package/path/version/API; READY does not mean flight authorization | READY or ONLINE_NOT_READY; expect root=layer6_v20261007_1032 and version=2026.10.7.0937; the current metadata is the same but cancel absent; probe.online_ready only has package scope | R1.04/R6.05 |
| `TRANSPORT` | GUI/FCU, forcing and fresh channels; no startup actuation of mere connection | prepare_online_transport_session: READY/NOT_READY; _session_open is true only after controls; stage/error is available; runtime not executed here | R4/R5/R6.05 |
| `CONTROL` | provider and current executable certificate + all Layer5 gates; ARM only current and full D_exec; startup/readiness issues no control command | nominal_control_ready is accepted only with explicit True; ground_arm_bootstrap is converted to DEFERRED_TO_CURRENT_D_EXEC and _prepare_ground_arm is rejected before each I/O | R7.07/R6.05 |
| `EXECUTION` | FINAL false → OBSERVATION_ONLY No actuation; FINAL valid → EXECUTED only with segment verification and latch cancellation; error → FAILED/HOLD | FAILED route HOLD carries HOLD_UNVERIFIED, cancel outcome/errors and unknown actuation after attempted submission; zero throttle/ACK never certifies physical safety | R6/R8.01 |
| `COMMISSION` | Prior loading must remain separate from the jurisdiction of the current decision | commission_online_control may return READY for binding prior; actuation_executed=false and means read-only; change dependency prior is in R2 | R2.01/R2.03 |

## Open and responsible disputes

| ID | Contract required | Existing Behavior / Limitation | Responsible |
|---|---|---|---|
| `F01` | Targeted override with latch stop and GUI verification; continuity and lifecycle separate to be accepted | R6.01/R6.02: targeted cancel and operation-bound retry/completion proof; repeat/lost-ACK/newer-command acceptance recorded. Segment/HOLD/lifecycle remain R6.03-R6.05. | R6.01/R6.02/R6.05 |
| `F06` | Register include_imu_samples and versioned status | R5.04-R5.06: versioned real status and bounded IMU history; correlation uses verified plant interval, invalid observations/replay rejected at consumption; no flight release | R5.01-R5.06 |
| `F12` | Demo border and production route are clear in the contract | run_demo_sequence has its own phase and safety literals commands; the result is not proof of L2-L7 and GNSS-denied decisions | R9.05 |

## Rules of Architecture

- TDOC owns the orchestration; Layer5 is the only valid executable decision authority, and GUI is the sole owner of MAVLink this path.
- Offline is only the prior guide; the need for an offline peer-to-peer instance is not defined for every online decision. The new L2/L3 state is the basis and the decision is from loop 2 to 7.
- integrity, version, hash, model, forcing and freshness are necessary; incompatible priors are not reused. Prior identity validity is not equivalent to FINAL or flight qualification.
- CALL_SHAPE_COMPATIBLE is signature matching only; closed readiness, heartbeat, ACK intake and demo are not proof of execution or production loop.
- The pilot-domain command is different from the actor-domain. Direct PWM, dummy FINAL, truth injection, and command outside the Layer5 decision are not allowed.
- No missing instances, time, quaternion, health or observation are filled with the default value or truth; the absence of data remains explicit.
- In this contract register reset, download, rebuild, tutorial, build Client, start stack and send command not run.
- The signature and producer are recorded from the AST; the semantic requirements come from source reading and are not reported as verified live behavior.

## Evidence of Source

All references in the audit have been matched to the actual file; SHA-256 is the files in CONTRACT_AUDIT.json.

- `adapter:_cancel_active` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:414`
- `adapter:_confirmed` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:659`
- `adapter:_environment_ready` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:382`
- `adapter:_evidence` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:535`
- `adapter:_fresh` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:170`
- `adapter:_get_client` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:148`
- `adapter:_ingress_from_status` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:487`
- `adapter:_prepare_ground_arm` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:333`
- `adapter:_snapshot` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:460`
- `adapter:_state` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:442`
- `adapter:_status` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:425`
- `adapter:commission_online_control` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:342`
- `adapter:invoke` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:547`
- `adapter:preflight` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:63`
- `adapter:prepare_online_control_session` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:306`
- `adapter:prepare_online_transport_session` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:190`
- `adapter:reset_online_session` → `TDOC_v20260911_2052/src/tddt_tdoc/adapters/layer6.py:349`
- `bridge:_bounded_exchange` → `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:114`
- `bridge:cancel` → `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:24`
- `bridge:exchange` → `TDOC_v20260911_2052/src/tddt_tdoc/layer6_bridge.py:28`
- `client:Layer6Client` → `layer6_v20261007_1032/src/layer6/client.py:111`
- `client:build_layer7_input` → `layer6_v20261007_1032/src/layer6/client.py:256`
- `client:close` → `layer6_v20261007_1032/src/layer6/client.py:156`
- `client:ensure_mavlink` → `layer6_v20261007_1032/src/layer6/client.py:282`
- `client:ensure_stack_started` → `layer6_v20261007_1032/src/layer6/client.py:195`
- `client:gui_status` → `layer6_v20261007_1032/src/layer6/client.py:237`
- `client:native_session_status` → `layer6_v20261007_1032/src/layer6/client.py:176`
- `client:run_demo_sequence` → `layer6_v20261007_1032/src/layer6/client.py:732`
- `client:segment_status` → `layer6_v20261007_1032/src/layer6/client.py:252`
- `client:stack_responding` → `layer6_v20261007_1032/src/layer6/client.py:173`
- `client:stop_stack` → `layer6_v20261007_1032/src/layer6/client.py:213`
- `client:submit` → `layer6_v20261007_1032/src/layer6/client.py:367`
- `client:submit_command` → `layer6_v20261007_1032/src/layer6/client.py:485`
- `client:wait_fcu_ready` → `layer6_v20261007_1032/src/layer6/client.py:305`
- `config:commit_segment_s:` → `TDOC_v20260911_2052/configs/tdoc.yaml:211`
- `config:execution_rate_hz:` → `TDOC_v20260911_2052/configs/tdoc.yaml:76`
- `config:expected_version: 2026.10.7.0937` → `TDOC_v20260911_2052/configs/tdoc.yaml:53`
- `config:fast_dt_s:` → `TDOC_v20260911_2052/configs/tdoc.yaml:121`
- `config:imu_max_age_s:` → `TDOC_v20260911_2052/configs/tdoc.yaml:66`
- `config:min_executed_samples_for_p99_claim:` → `TDOC_v20260911_2052/configs/tdoc.yaml:190`
- `config:telemetry_max_age_s:` → `TDOC_v20260911_2052/configs/tdoc.yaml:65`
- `correlation:observe` → `layer6_v20261007_1032/src/layer6/command_correlation.py:131`
- `correlation:record_send` → `layer6_v20261007_1032/src/layer6/command_correlation.py:92`
- `correlation:snapshot` → `layer6_v20261007_1032/src/layer6/command_correlation.py:148`
- `correlation:verified_send_bounds` → `layer6_v20261007_1032/src/layer6/command_correlation.py:159`
- `envelope:PilotCommand` → `layer6_v20261007_1032/src/layer6/contracts.py:7`
- `envelope:from_dict` → `layer6_v20261007_1032/src/layer6/contracts.py:40`
- `executor:accept` → `layer6_v20261007_1032/src/layer6/executor.py:14`
- `executor:tick` → `layer6_v20261007_1032/src/layer6/executor.py:62`
- `feedback:build_execution_evidence` → `layer6_v20261007_1032/src/layer6/feedback.py:78`
- `feedback:build_layer7_input` → `layer6_v20261007_1032/src/layer6/feedback.py:159`
- `feedback:current_state_from_gui` → `layer6_v20261007_1032/src/layer6/feedback.py:29`
- `gui:_poll_virtual_pilot` → `layer6_v20261007_1032/src/gui/phoenix_f310_gui.py:713`
- `gui:_send_virtual_status` → `layer6_v20261007_1032/src/gui/phoenix_f310_gui.py:668`
- `gui:_virtual_status_payload` → `layer6_v20261007_1032/src/gui/phoenix_f310_gui.py:591`
- `gui:control_tick` → `layer6_v20261007_1032/src/gui/phoenix_f310_gui.py:836`
- `gui_config:max_pitch:` → `layer6_v20261007_1032/gui/config/f310_phoenix.yaml:8`
- `gui_config:update_hz:` → `layer6_v20261007_1032/gui/config/f310_phoenix.yaml:5`
- `health:actuator_feedback` → `TDOC_v20260911_2052/src/tddt_tdoc/native_control_binding.py:11`
- `health:fcu_estimator_ready` → `TDOC_v20260911_2052/src/tddt_tdoc/native_control_binding.py:53`
- `health:ground_contact` → `TDOC_v20260911_2052/src/tddt_tdoc/native_control_binding.py:32`
- `imu_consumer:canonical_imu` → `TDOC_v20260911_2052/src/tddt_tdoc/online_imu.py:24`
- `imu_consumer:measured_intervals` → `TDOC_v20260911_2052/src/tddt_tdoc/online_imu.py:69`
- `link:_record_telemetry` → `layer6_v20261007_1032/src/layer6/mavlink_link.py:182`
- `link:drain` → `layer6_v20261007_1032/src/layer6/mavlink_link.py:186`
- `link:received_channels` → `layer6_v20261007_1032/src/layer6/mavlink_link.py:101`
- `link:send_manual` → `layer6_v20261007_1032/src/layer6/mavlink_link.py:113`
- `native_session:status` → `layer6_v20261007_1032/src/layer6/native_session.py:46`
- `normalization:evaluate` → `layer6_v20261007_1032/src/layer6/telemetry_normalization.py:124`
- `normalization:normalize` → `layer6_v20261007_1032/src/layer6/telemetry_normalization.py:17`
- `project:version=` → `layer6_v20261007_1032/pyproject.toml:6`
- `segments:SegmentExecution` → `layer6_v20261007_1032/src/layer6/segments.py:32`
- `sender_contract:native_source_contract` → `layer6_v20261007_1032/src/layer6/telemetry_source.py:9`
- `service:main` → `layer6_v20261007_1032/src/layer6/service.py:10`
- `status:project_status` → `layer6_v20261007_1032/src/layer6/status.py:102`
- `status:status_response` → `layer6_v20261007_1032/src/layer6/status.py:200`
- `telemetry:ingest` → `layer6_v20261007_1032/src/layer6/telemetry.py:66`
- `telemetry:snapshot` → `layer6_v20261007_1032/src/layer6/telemetry.py:114`
- `validation:validate` → `layer6_v20261007_1032/src/layer6/validation.py:11`
- `virtual:_send` → `layer6_v20261007_1032/src/layer6/virtual_pilot.py:13`
- `virtual:release` → `layer6_v20261007_1032/src/layer6/virtual_pilot.py:103`
- `virtual:segment_status` → `layer6_v20261007_1032/src/layer6/virtual_pilot.py:38`
- `virtual:status` → `layer6_v20261007_1032/src/layer6/virtual_pilot.py:106`
- `virtual:wait_for` → `layer6_v20261007_1032/src/layer6/virtual_pilot.py:132`

## General Client List

The general addition methods are separated from the TDOC production path; the demo execution is not the reason the loop is closed.

- `__init__(self, endpoint: str='127.0.0.1:14661', *, timeout: float=2.0, gui_endpoint: str='127.0.0.1:14660', start_if_needed: bool=False, flightstack_dir: str | None=None, terminal: str | None=None, startup_check: float=3.0, lifecycle_debug: bool=False, startup_timeout: float=20.0)`; Direct consumption of TDOC
- `close(self) -> None`; Direct consumption of TDOC
- `stack_responding(self, timeout: float=0.4) -> bool`; Direct consumption of TDOC
- `native_session_status(self)`; Direct consumption of TDOC
- `start_stack(self) -> Mapping[str, Any]`; out of TDOC boundary direct recall; run_demo_sequence is the demo path
- `ensure_stack_started(self, timeout: float=20.0) -> Mapping[str, Any]`; Direct consumption of TDOC
- `stop_stack(self, *, verbose: bool | None=None) -> Mapping[str, Any]`; Direct consumption of TDOC
- `restart_stack(self) -> Mapping[str, Any]`; out of TDOC boundary direct recall; run_demo_sequence is the demo path
- `gui_status(self, timeout: float=0.8, *, include_imu_samples: bool=False) -> Mapping[str, Any] | None`; Direct consumption of TDOC
- `telemetry_history(self, *, after_seq: int=0, limit: int=16, channels: Sequence[str] | None=None, session_id: str | None=None, through_seq: int | None=None, timeout: float=0.8) -> Mapping[str, Any] | None`; out of TDOC boundary direct recall; run_demo_sequence is the demo path
- `segment_status(self, *, transaction_id, command_instance_id, timeout=0.8)`; Direct consumption of TDOC
- `build_layer7_input(self, layer5_packet: Mapping[str, Any], *, ack: Layer6Ack | None=None, status: Mapping[str, Any] | None=None, prediction_evidence: Any=None, network_snapshot: Any=None) -> Mapping[str, Any]`; Direct consumption of TDOC
- `request_mavlink_connect(self) -> None`; out of TDOC boundary direct recall; run_demo_sequence is the demo path
- `ensure_mavlink(self, timeout: float=12.0) -> Mapping[str, Any]`; Direct consumption of TDOC
- `wait_for_status(self, predicate, *, timeout: float=8.0, interval: float=0.15)`; out of TDOC boundary direct recall; run_demo_sequence is the demo path
- `wait_fcu_ready(self, timeout: float=20.0, stable_samples: int=3) -> Mapping[str, Any]`; Direct consumption of TDOC
- `submit(self, packet: Mapping[str, Any], *, timeout: float | None=None) -> Layer6Ack`; Direct consumption of TDOC
- `cancel(self, *, transaction_id=None, reason='TDOC_HOLD', timeout=None) -> Layer6Ack`; Direct consumption of TDOC
- `submit_command(self, u_cmd: Sequence[float], *, mode: str | None=None, discrete: Sequence[str]=(), transaction_id: str | None=None, ttl_s: float=5.0, tau_apply: float | None=None, safety: Mapping[str, Any] | None=None, constraints: Mapping[str, Any] | None=None, confidence: float | None=None, provenance: Mapping[str, Any] | None=None, version: str='external-client-v2', execution_rate_hz: float | None=None) -> Layer6Ack`; out of TDOC boundary direct recall; run_demo_sequence is the demo path
- `run_demo_sequence(self, *, seed: int=42, time_scale: float=1.0, rate_hz: float=30.0, connect_timeout: float=12.0, verify_timeout: float=8.0, landing_timeout: float=20.0, arm_retries: int=3, disarm_retries: int=3) -> None`; out of TDOC boundary direct recall; run_demo_sequence is the demo path

## Review of R7.07

`submit_command` direct consumption was removed from TDOC. Layer6 public API continues to have it; ARM in TDOC must be evaluated along with current D_exec and from `invoke → submit` path. Old bootstrap does not issue any commands.
