const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/controllers/digital_employee.py";
let content = fs.readFileSync(path, "utf-8");

// Find the get method and add get_skills handling
const oldGet = "    @tornado.web.authenticated\n    def get(self):\n        \"\"\"\u663e\u793a\u6570\u5b57\u5458\u5de5\u5217\u8868\"\"\"\n        employees = DigitalEmployeeRepository.get_all_employees()\n        model_engines_data = ModelEngineRepository.get_all_engines()\n        model_engines = model_engines_data.get('data', [])\n        skills = DigitalEmployeeRepository.get_all_skills()\n        \n        self.render(\"digital_employee_list.html\",\n                   title=\"\u6570\u5b57\u5458\u5de5\u7ba1\u7406\",\n                   username=self.current_user,\n                   employees=employees,\n                   model_engines=model_engines,\n                   skills=skills,\n                   model_engines_json=json.dumps(model_engines),\n                   employees_json=json.dumps(employees),\n                   skills_json=json.dumps(skills))";

const newGet = "    @tornado.web.authenticated\n    def get(self):\n        \"\"\"\u663e\u793a\u6570\u5b57\u5458\u5de5\u5217\u8868\"\"\"\n        # \u5904\u7406\u83b7\u53d6\u5458\u5de5\u6280\u80fdID\u5217\u8868\u7684API\u8bf7\u6c42\n        if self.get_argument('get_skills', None):\n            employee_id = self.get_argument('employee_id', '')\n            if employee_id.isdigit():\n                skill_ids = DigitalEmployeeRepository.get_employee_skill_ids(int(employee_id))\n                self.write(json.dumps({'status': 'success', 'data': skill_ids}))\n            else:\n                self.write(json.dumps({'status': 'error', 'message': '\u65e0\u6548\u7684\u5458\u5de5ID'}))\n            return\n        \n        employees = DigitalEmployeeRepository.get_all_employees()\n        model_engines_data = ModelEngineRepository.get_all_engines()\n        model_engines = model_engines_data.get('data', [])\n        skills = DigitalEmployeeRepository.get_all_skills()\n        \n        self.render(\"digital_employee_list.html\",\n                   title=\"\u6570\u5b57\u5458\u5de5\u7ba1\u7406\",\n                   username=self.current_user,\n                   employees=employees,\n                   model_engines=model_engines,\n                   skills=skills,\n                   model_engines_json=json.dumps(model_engines),\n                   employees_json=json.dumps(employees),\n                   skills_json=json.dumps(skills))";

if (content.includes(oldGet)) {
    content = content.replace(oldGet, newGet);
    fs.writeFileSync(path, content, "utf-8");
    console.log("OK: digital_employee.py fixed");
} else {
    console.log("FAIL: Pattern not found");
}
