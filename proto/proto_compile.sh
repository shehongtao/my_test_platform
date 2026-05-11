proto_list="behavior.proto\
            fault_code_injection/fault_code_injection.proto\
            voice/match_voice_asr.proto\
            voice/voice_request.proto\
            voice/wake_up.proto\
            ota_service/ota_service.proto\
            ota_service/topic_frame_rate.proto\
            motion_control/locomotion_trajectory.proto\
            motion_control/finger_trajectory.proto\
            motion_control/head_trajectory.proto\
            motion_control/scalar_trajectory.proto\
            motion_control/waist_trajectory.proto\
            motion_control/body_state.proto\
            scenario_data.proto\
            task_config.proto\
            result/eval_result.proto\
            result/verify_case_result.proto\
            result/verify_step_result.proto"

PWD="$( realpath "$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )" )"
echo $PWD
PROTO_OUT_DIR=$PWD/../proto_out
mkdir -p $PROTO_OUT_DIR

for proto in $proto_list
do
  echo $proto
  protoc  --experimental_allow_proto3_optional $proto --python_out=$PROTO_OUT_DIR
done
echo done
