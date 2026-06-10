const fs = require("fs");
const path = "D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app/models/conversation.py";
let c = fs.readFileSync(path, "utf-8");

// Find the second (non-weather) AI call section
const idx1 = c.indexOf('if employee.get("model_engine_id"):');
const idx2 = c.indexOf('if employee.get("model_engine_id"):', idx1 + 10);

// Find the section to replace: from the second "if employee.get" to "templates = ["
const templatesIdx = c.indexOf("templates = [", idx2);

const oldSection = c.substring(idx2, templatesIdx);

const newSection = `            # 非天气查询：调用AI模型（不注入天气相关技能prompt）
            if employee.get("model_engine_id"):
                engine = ModelEngineRepository.get_engine_by_id(employee["model_engine_id"])
                if engine and engine.get("api_key") and engine.get("base_url"):
                    try:
                        from openai import OpenAI
                        client = OpenAI(api_key=engine["api_key"], base_url=engine["base_url"])

                        system_prompt = f"\u4f60\u662f{employee['name']}\uff0c\u4e00\u4e2a\u667a\u80fd\u52a9\u624b\u3002\u8bf7\u6839\u636e\u5bf9\u8bdd\u5386\u53f2\u56de\u7b54\u7528\u6237\u95ee\u9898\u3002"
                        
                        # \u4ec5\u6ce8\u5165\u975e\u5929\u6c14\u76f8\u5173\u6280\u80fd\u7684prompt
                        non_weather_skills = [s for s in skills if "\u5929\u6c14" not in s.get("name", "")]
                        if skill_names:
                            non_weather_names = [s["name"] for s in non_weather_skills if s.get("name")]
                            if non_weather_names:
                                system_prompt += f"\u4f60\u7684\u6280\u80fd\u5305\u62ec\uff1a{', '.join(non_weather_names)}\u3002"
                        for skill in non_weather_skills:
                            if skill.get("prompt"):
                                system_prompt += f"\\n{skill['prompt']}"

                        chat_messages = [{"role": "system", "content": system_prompt}]
                        for msg in messages[-6:]:
                            role = "user" if msg.get("sender_type") == 1 else "assistant"
                            chat_messages.append({"role": role, "content": msg["content"]})

                        response = client.chat.completions.create(
                            model=engine["model_name"],
                            messages=chat_messages,
                            max_tokens=500,
                            temperature=0.7,
                        )
                        reply = response.choices[0].message.content.strip()
                        if reply:
                            return reply
                    except Exception:
                        pass

            # 没有模型引擎或AI失败时的兜底回复
            templates = [`;

// Safety check
if (c.includes(oldSection) && idx2 > 0 && templatesIdx > idx2) {
    c = c.replace(oldSection, newSection);
    fs.writeFileSync(path, c, "utf-8");
    console.log("OK: Non-weather AI prompt fixed - weather skills excluded");
} else {
    console.log("FAIL: Section not found properly");
    console.log("idx2:", idx2, "templatesIdx:", templatesIdx);
    console.log("oldSection length:", oldSection.length);
    console.log("Contains:", c.includes(oldSection));
}
