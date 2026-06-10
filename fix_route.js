const fs = require("fs");
let c = fs.readFileSync("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app.py", "utf-8");
c = c.replace('(r"/admin", HomeHandler),', '(r"/admin", HomeHandler),\n            (r"/admin/", HomeHandler),');
fs.writeFileSync("D:/ClassWkSpace/20260601Xhclass01/day3/XHAgentOs/app.py", c, "utf-8");
console.log("OK: /admin/ route added");
