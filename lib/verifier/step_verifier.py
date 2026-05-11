import copy

class StepVerifier:
    # case执行的step 校验，对接口返回的数据进行校验
    def __init__(self):
        self.step_count = 0
        self.passed_count = 0
        self.failed_count = 0
        self.crashed_count = 0
        self.step_result = {"step": "", "name": "", "verify_result": "", "param": ""}
        self.steps_verify_result = "Passed"
        self.step_result_list = []

    def verify(self, infer_step_result_list):
        # verify 仅验证接口返回值 status 是否正确，不验证 post与get的结果对比。
        # step_x, verify_result, step_name,
        step_verify_flag = "Passed"
        for method_result in infer_step_result_list:
            self.step_count += 1
            step_result = copy.deepcopy(self.step_result)
            step_result["step"] = f"step_{self.step_count}"
            step_result["name"] = method_result['chinese_name']
            response = method_result['result']["res"]
            param = method_result['result']["param"]
            step_result["param"] = param
            step_result["step_response"] = response["text"]
            if response["status_code"] == 200:
                step_result["verify_result"] = "Passed"
                self.passed_count += 1
            else:
                step_result["verify_result"] = "Failed"
                step_verify_flag = "Failed"
                self.failed_count += 1
            self.step_result_list.append(step_result)
        self.steps_verify_result = step_verify_flag