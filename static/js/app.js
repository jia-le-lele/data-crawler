let currentPlugin = null;
let currentTaskId = null;

// ========== 初始化 ==========
document.addEventListener("DOMContentLoaded", () => {
    loadPlugins();
    loadTasks();
});

// ========== 插件列表 ==========
async function loadPlugins() {
    const res = await fetch("/api/plugins");
    const plugins = await res.json();
    const container = document.getElementById("plugins-container");
    container.innerHTML = "";

    plugins.forEach((p) => {
        const card = document.createElement("div");
        card.className = "plugin-card";
        card.dataset.name = p.name;
        card.innerHTML = `
            <div class="name">${p.name}</div>
            <div class="desc">${p.description}</div>
            <div class="meta">v${p.version} · ${p.author}</div>
        `;
        card.addEventListener("click", () => selectPlugin(p, card));
        container.appendChild(card);
    });
}

function selectPlugin(plugin, cardEl) {
    // 高亮
    document.querySelectorAll(".plugin-card").forEach((c) => c.classList.remove("active"));
    cardEl.classList.add("active");

    currentPlugin = plugin;
    document.getElementById("plugin-title").textContent = plugin.name;
    document.getElementById("plugin-desc").textContent = plugin.description;

    // 渲染参数表单
    const paramsContainer = document.getElementById("params-container");
    paramsContainer.innerHTML = "";
    (plugin.params || []).forEach((p) => {
        const group = document.createElement("div");
        group.className = "param-group";

        const label = document.createElement("label");
        label.textContent = p.label + (p.required ? " *" : "");
        group.appendChild(label);

        if (p.type === "select") {
            const select = document.createElement("select");
            select.name = p.key;
            (p.options || []).forEach((opt) => {
                const option = document.createElement("option");
                option.value = opt;
                option.textContent = opt;
                if (opt === p.default) option.selected = true;
                select.appendChild(option);
            });
            group.appendChild(select);
        } else {
            const input = document.createElement("input");
            input.type = p.type === "number" ? "number" : "text";
            input.name = p.key;
            input.value = p.default ?? "";
            if (p.required) input.required = true;
            group.appendChild(input);
        }

        paramsContainer.appendChild(group);
    });

    // 显示配置面板
    showPanel("config-panel");
}

// ========== 开始采集 ==========
document.getElementById("param-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!currentPlugin) return;

    const btn = document.getElementById("start-btn");
    btn.disabled = true;
    btn.textContent = "采集中...";

    // 收集参数
    const params = {};
    document.querySelectorAll("#param-form [name]").forEach((el) => {
        params[el.name] = el.type === "number" ? Number(el.value) : el.value;
    });

    try {
        const res = await fetch("/api/crawl", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ plugin_name: currentPlugin.name, params }),
        });
        const result = await res.json();
        currentTaskId = result.task_id;

        showPanel("progress-panel");
        pollTask(result.task_id);
    } catch (err) {
        alert("请求失败: " + err.message);
        btn.disabled = false;
        btn.textContent = "开始采集";
    }
});

// ========== 轮询任务状态 ==========
async function pollTask(taskId) {
    const fill = document.getElementById("progress-fill");
    const text = document.getElementById("progress-text");

    fill.className = "progress-fill running";
    text.textContent = "正在采集数据...";

    const interval = setInterval(async () => {
        try {
            const res = await fetch(`/api/tasks/${taskId}`);
            const task = await res.json();

            if (task.status === "done") {
                clearInterval(interval);
                fill.className = "progress-fill done";
                text.textContent = `采集完成，共 ${task.row_count} 条数据`;
                loadResults(taskId);
                loadTasks();
                document.getElementById("start-btn").disabled = false;
                document.getElementById("start-btn").textContent = "开始采集";
            } else if (task.status === "error") {
                clearInterval(interval);
                fill.className = "progress-fill error";
                text.textContent = "采集失败，请检查日志";
                document.getElementById("start-btn").disabled = false;
                document.getElementById("start-btn").textContent = "开始采集";
            }
        } catch (err) {
            clearInterval(interval);
            text.textContent = "轮询失败: " + err.message;
        }
    }, 1500);
}

// ========== 结果展示 ==========
async function loadResults(taskId) {
    const res = await fetch(`/api/tasks/${taskId}`);
    const task = await res.json();
    const data = task.data || [];

    if (data.length === 0) {
        document.getElementById("result-count").textContent = "(无数据)";
        showPanel("result-panel");
        return;
    }

    document.getElementById("result-count").textContent = `(${data.length} 条)`;

    // 表头
    const thead = document.getElementById("result-thead");
    const keys = Object.keys(data[0]);
    thead.innerHTML = "<tr>" + keys.map((k) => `<th>${k}</th>`).join("") + "</tr>";

    // 表体
    const tbody = document.getElementById("result-tbody");
    tbody.innerHTML = "";
    data.forEach((row) => {
        const tr = document.createElement("tr");
        keys.forEach((k) => {
            const td = document.createElement("td");
            const val = row[k] || "";
            if (val.startsWith("http")) {
                td.innerHTML = `<a href="${val}" target="_blank" rel="noopener">${val}</a>`;
            } else {
                td.textContent = val;
            }
            tr.appendChild(td);
        });
        tbody.appendChild(tr);
    });

    showPanel("result-panel");
}

// ========== 导出 ==========
function exportData(format) {
    if (!currentTaskId) return;
    window.open(`/api/export/${currentTaskId}?format=${format}`);
}

// ========== 任务历史 ==========
async function loadTasks() {
    const res = await fetch("/api/tasks");
    const tasks = await res.json();
    const container = document.getElementById("task-list");

    if (tasks.length === 0) {
        container.innerHTML = '<p style="color:var(--text-dim);font-size:13px;padding:20px 0;">暂无采集记录</p>';
        return;
    }

    container.innerHTML = tasks
        .map(
            (t) => `
        <div class="task-item" onclick="viewTask(${t.id})">
            <div class="task-status ${t.status}"></div>
            <div class="task-info">
                <div class="task-name">${t.plugin_name}</div>
                <div class="task-meta">${formatTime(t.created_at)} · ${t.row_count} 条</div>
            </div>
            <div class="task-actions">
                <button class="btn small" onclick="event.stopPropagation();window.open('/api/export/${t.id}?format=csv')">CSV</button>
                <button class="btn small" onclick="event.stopPropagation();window.open('/api/export/${t.id}?format=json')">JSON</button>
            </div>
        </div>`
        )
        .join("");
}

async function viewTask(taskId) {
    currentTaskId = taskId;
    const res = await fetch(`/api/tasks/${taskId}`);
    const task = await res.json();

    if (task.data && task.data.length > 0) {
        // 高亮对应插件
        document.querySelectorAll(".plugin-card").forEach((c) => {
            c.classList.toggle("active", c.dataset.name === task.plugin_name);
        });
        loadResults(taskId);
    }
}

// ========== 工具函数 ==========
function showPanel(panelId) {
    document.querySelectorAll(".workspace-content").forEach((el) => {
        el.classList.add("hidden");
    });
    // 始终显示历史
    document.getElementById("history-panel").classList.remove("hidden");
    document.getElementById(panelId).classList.remove("hidden");
}

function formatTime(ts) {
    if (!ts) return "-";
    const d = new Date(ts * 1000);
    return `${d.getMonth() + 1}/${d.getDate()} ${d.getHours()}:${String(d.getMinutes()).padStart(2, "0")}`;
}
