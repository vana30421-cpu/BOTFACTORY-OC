export default {
  async scheduled(event, env, ctx) {
    const KANOPY_URL = env.KANOPY_URL || "https://kanopy.onrender.com";
    const GITHUB_REPO = env.GITHUB_REPO || "vana30421-cpu/botfactory";
    const GITHUB_WORKFLOW = env.GITHUB_WORKFLOW || "opencode-task.yml";
    const GITHUB_TOKEN = env.GITHUB_TOKEN || "";
    const REPORT_BOT_TOKEN = env.REPORT_BOT_TOKEN || "";
    const REPORT_CHAT_ID = env.REPORT_CHAT_ID || "";

    // 1. Login to Kanopy
    let cookie = "";
    try {
      const loginRes = await fetch(KANOPY_URL + "/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Origin": KANOPY_URL },
        body: JSON.stringify({ username: env.KANOPY_ADMIN_USER, password: env.KANOPY_ADMIN_PASSWORD })
      });
      const setCookie = loginRes.headers.get("set-cookie");
      if (setCookie) cookie = setCookie.split(";")[0];
    } catch (e) {
      console.error("Kanopy login failed:", e);
    }

    // 2. Fetch tasks
    let tasks = [];
    try {
      const res = await fetch(KANOPY_URL + "/api/export", {
        headers: { "Cookie": cookie, "Origin": KANOPY_URL }
      });
      const data = await res.json();
      tasks = Array.isArray(data) ? data : (data.tasks || []);
    } catch (e) {
      console.error("Kanopy export failed:", e);
    }

    const todo = tasks.filter(t => ["todo","сделать","to do"].includes(String(t.status||"").toLowerCase()));
    const doing = tasks.filter(t => ["doing","в работе"].includes(String(t.status||"").toLowerCase()));
    const done = tasks.filter(t => ["done","готово"].includes(String(t.status||"").toLowerCase()));

    // 3. Build report
    const msk = new Date(Date.now() + 3*3600*1000).toISOString().slice(0,16).replace("T"," ") + " МСК";
    let report = `${msk} | в работе: ${doing.length} | в очереди: ${todo.length} | готово: ${done.length}`;
    if (doing.length) report += "\n" + doing.map(t => `  - #${t.id} ${String(t.title||"").slice(0,60)}`).join("\n");
    if (todo.length) report += "\n" + todo.slice(0,5).map(t => `  - todo #${t.id} ${String(t.title||"").slice(0,60)}`).join("\n");

    // 4. Send report to Telegram (if configured)
    if (REPORT_BOT_TOKEN && REPORT_CHAT_ID) {
      try {
        await fetch(`https://api.telegram.org/bot${REPORT_BOT_TOKEN}/sendMessage`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ chat_id: REPORT_CHAT_ID, text: report })
        });
      } catch (e) {
        console.error("Telegram report failed:", e);
      }
    } else {
      console.log(report);
    }

    // 5. Launch workflow in botfactory if there is a todo task and no active run
    if (todo.length > 0 && GITHUB_TOKEN) {
      try {
        const runsRes = await fetch(`https://api.github.com/repos/${GITHUB_REPO}/actions/workflows/${GITHUB_WORKFLOW}/runs?status=in_progress&per_page=1`, {
          headers: { "Authorization": `Bearer ${GITHUB_TOKEN}`, "Accept": "application/vnd.github+json" }
        });
        const runsData = await runsRes.json();
        const activeRuns = runsData.workflow_runs || [];
        if (activeRuns.length === 0) {
          await fetch(`https://api.github.com/repos/${GITHUB_REPO}/actions/workflows/${GITHUB_WORKFLOW}/dispatches`, {
            method: "POST",
            headers: { "Authorization": `Bearer ${GITHUB_TOKEN}`, "Accept": "application/vnd.github+json", "Content-Type": "application/json" },
            body: JSON.stringify({ ref: "main" })
          });
        }
      } catch (e) {
        console.error("GitHub dispatch failed:", e);
      }
    }
  }
};