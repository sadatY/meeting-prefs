from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
import os

app = FastAPI()

mongo_url = os.getenv("MONGO_URL", "mongodb://mongo:27017/")
client = MongoClient(mongo_url)
db = client["assistant_db"]
collection = db["preferences_list"]

class PreferenceRule(BaseModel):
    days: list[str]
    start_time: str
    end_time: str

@app.get("/", response_class=HTMLResponse)
def read_root():
    return """
    <!DOCTYPE html>
    <html lang="fa" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>مدیریت ترجیحات زمانی جلسات</title>
        <style>
            :root {
                --primary: #2563eb;
                --primary-hover: #1d4ed8;
                --bg: #f1f5f9;
                --card: #ffffff;
                --text: #1e293b;
                --muted: #64748b;
                --border: #e2e8f0;
                --danger: #ef4444;
            }
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body {
                font-family: Tahoma, 'Segoe UI', sans-serif;
                background: var(--bg);
                color: var(--text);
                padding: 30px 15px;
                line-height: 1.6;
            }
            .container { max-width: 850px; margin: 0 auto; }
            .header { text-align: center; margin-bottom: 25px; }
            .header h2 { font-size: 22px; color: #0f172a; margin-bottom: 6px; }
            .header p { font-size: 13px; color: var(--muted); }
            .card {
                background: var(--card);
                border-radius: 12px;
                padding: 24px;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.04);
                border: 1px solid var(--border);
                margin-bottom: 24px;
            }
            .grid-2 { display: grid; grid-template-columns: 1.3fr 1fr; gap: 24px; }
            @media (max-width: 700px) { .grid-2 { grid-template-columns: 1fr; } }
            .section-title { font-size: 14px; font-weight: bold; margin-bottom: 12px; color: #334155; }
            .days-grid { display: flex; flex-wrap: wrap; gap: 8px; }
            .day-chip {
                padding: 8px 14px;
                border: 1px solid var(--border);
                border-radius: 8px;
                cursor: pointer;
                font-size: 13px;
                background: #f8fafc;
                transition: all 0.15s ease;
                user-select: none;
            }
            .day-chip:hover { border-color: var(--primary); }
            .day-chip.active { background: var(--primary); color: white; border-color: var(--primary); font-weight: bold; }
            .day-chip.all-days {
                width: 100%;
                text-align: center;
                background: #eff6ff;
                border-color: #bfdbfe;
                color: #1e40af;
                font-weight: bold;
                margin-bottom: 4px;
            }
            .day-chip.all-days.active { background: #1e40af; color: white; border-color: #1e40af; }
            .time-row { display: flex; gap: 12px; align-items: center; }
            .time-group { flex: 1; }
            .time-group label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 5px; }
            input[type="time"] {
                width: 100%;
                padding: 9px 10px;
                border: 1px solid var(--border);
                border-radius: 8px;
                font-family: Tahoma, sans-serif;
                font-size: 13px;
                background: #fff;
            }
            .presets { display: flex; gap: 6px; margin-top: 12px; flex-wrap: wrap; }
            .preset-btn {
                font-size: 11px;
                padding: 5px 10px;
                border-radius: 6px;
                border: 1px solid var(--border);
                background: #f8fafc;
                cursor: pointer;
                font-family: Tahoma;
                color: #475569;
            }
            .preset-btn:hover { background: #e2e8f0; }
            .submit-btn {
                width: 100%;
                margin-top: 20px;
                padding: 12px;
                background: var(--primary);
                color: white;
                border: none;
                border-radius: 8px;
                font-family: Tahoma;
                font-size: 14px;
                font-weight: bold;
                cursor: pointer;
            }
            .submit-btn:hover { background: var(--primary-hover); }
            #msg { margin-top: 12px; text-align: center; font-size: 13px; font-weight: bold; min-height: 20px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }
            th, td { padding: 12px; text-align: right; border-bottom: 1px solid var(--border); }
            th { background: #f8fafc; color: #475569; font-weight: bold; }
            .badge {
                display: inline-block;
                background: #eff6ff;
                color: #1d4ed8;
                padding: 3px 8px;
                border-radius: 6px;
                font-size: 12px;
                margin: 2px;
                border: 1px solid #dbeafe;
            }
            .badge.all { background: #fef3c7; color: #92400e; border-color: #fde68a; }
            .del-btn {
                background: #fee2e2;
                color: var(--danger);
                border: none;
                padding: 5px 10px;
                border-radius: 6px;
                cursor: pointer;
                font-family: Tahoma;
                font-size: 12px;
            }
            .del-btn:hover { background: #fecaca; }
            .empty-state { text-align: center; color: var(--muted); padding: 25px; font-size: 13px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h2>تنظیمات ترجیح زمانی جلسات</h2>
                <p>روزها و بازه‌های ساعتی مناسب خود را برای زمان‌بندی هوشمند جلسات مشخص کنید</p>
            </div>
            <div class="card">
                <div class="grid-2">
                    <div>
                        <div class="section-title">۱. انتخاب روزهای هفته</div>
                        <div class="days-grid" id="daysContainer">
                            <div class="day-chip all-days" id="allDaysBtn" onclick="toggleAllDays()">همه روزهای هفته</div>
                            <div class="day-chip" data-day="شنبه" onclick="toggleDay(this)">شنبه</div>
                            <div class="day-chip" data-day="یکشنبه" onclick="toggleDay(this)">یکشنبه</div>
                            <div class="day-chip" data-day="دوشنبه" onclick="toggleDay(this)">دوشنبه</div>
                            <div class="day-chip" data-day="سه‌شنبه" onclick="toggleDay(this)">سه‌شنبه</div>
                            <div class="day-chip" data-day="چهارشنبه" onclick="toggleDay(this)">چهارشنبه</div>
                            <div class="day-chip" data-day="پنج‌شنبه" onclick="toggleDay(this)">پنج‌شنبه</div>
                            <div class="day-chip" data-day="جمعه" onclick="toggleDay(this)">جمعه</div>
                        </div>
                    </div>
                    <div>
                        <div class="section-title">۲. انتخاب بازه ساعتی</div>
                        <div class="time-row">
                            <div class="time-group">
                                <label>از ساعت:</label>
                                <input type="time" id="startTime" value="09:00">
                            </div>
                            <div class="time-group">
                                <label>تا ساعت:</label>
                                <input type="time" id="endTime" value="13:00">
                            </div>
                        </div>
                        <div class="presets">
                            <button type="button" class="preset-btn" onclick="setPreset('08:00','12:00')">صبح (۸ تا ۱۲)</button>
                            <button type="button" class="preset-btn" onclick="setPreset('12:00','16:00')">ظهر (۱۲ تا ۱۶)</button>
                            <button type="button" class="preset-btn" onclick="setPreset('16:00','20:00')">عصر (۱۶ تا ۲۰)</button>
                        </div>
                    </div>
                </div>
                <button class="submit-btn" onclick="saveRule()">افزودن و ذخیره ترجیح زمانی</button>
                <div id="msg"></div>
            </div>
            <div class="card">
                <div class="section-title">جدول ترجیحات زمانی ذخیره‌شده</div>
                <div id="tableWrapper"></div>
            </div>
        </div>
        <script>
            function toggleAllDays() {
                const allBtn = document.getElementById("allDaysBtn");
                const isActive = !allBtn.classList.contains("active");
                allBtn.classList.toggle("active", isActive);
                document.querySelectorAll(".day-chip[data-day]").forEach(el => el.classList.toggle("active", isActive));
            }
            function toggleDay(el) {
                el.classList.toggle("active");
                const selectedCount = document.querySelectorAll(".day-chip[data-day].active").length;
                document.getElementById("allDaysBtn").classList.toggle("active", selectedCount === 7);
            }
            function setPreset(start, end) {
                document.getElementById("startTime").value = start;
                document.getElementById("endTime").value = end;
            }
            async function loadRules() {
                const res = await fetch("preferences");
                const rules = await res.json();
                const wrapper = document.getElementById("tableWrapper");
                if (!rules.length) {
                    wrapper.innerHTML = '<div class="empty-state">هنوز هیچ ترجیح زمانی ثبت نشده است. از فرم بالا اولین مورد را اضافه کنید.</div>';
                    return;
                }
                let rows = rules.map((r, idx) => {
                    const isEveryDay = r.days.length === 7;
                    const daysHtml = isEveryDay
                        ? '<span class="badge all">همه روزهای هفته</span>'
                        : r.days.map(d => `<span class="badge">${d}</span>`).join("");
                    return `
                        <tr>
                            <td>${idx + 1}</td>
                            <td>${daysHtml}</td>
                            <td dir="ltr" style="text-align:right; font-weight:bold;">${r.start_time} تا ${r.end_time}</td>
                            <td><button class="del-btn" onclick="deleteRule('${r.id}')">حذف</button></td>
                        </tr>
                    `;
                }).join("");
                wrapper.innerHTML = `
                    <table>
                        <thead>
                            <tr>
                                <th style="width: 50px;">#</th>
                                <th>روزهای انتخاب‌شده</th>
                                <th>بازه ساعتی</th>
                                <th style="width: 80px;">عملیات</th>
                            </tr>
                        </thead>
                        <tbody>${rows}</tbody>
                    </table>
                `;
            }
            async function saveRule() {
                const msg = document.getElementById("msg");
                const selectedDays = Array.from(document.querySelectorAll(".day-chip[data-day].active")).map(el => el.getAttribute("data-day"));
                const startTime = document.getElementById("startTime").value;
                const endTime = document.getElementById("endTime").value;
                if (selectedDays.length === 0) {
                    msg.style.color = "#ef4444";
                    msg.innerText = "لطفاً حداقل یک روز یا «همه روزهای هفته» را انتخاب کنید.";
                    return;
                }
                if (!startTime || !endTime || startTime >= endTime) {
                    msg.style.color = "#ef4444";
                    msg.innerText = "ساعت پایان باید بزرگ‌تر از ساعت شروع باشد.";
                    return;
                }
                msg.style.color = "#2563eb";
                msg.innerText = "در حال ذخیره...";
                try {
                    const res = await fetch("preferences", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ days: selectedDays, start_time: startTime, end_time: endTime })
                    });
                    if (res.ok) {
                        msg.style.color = "#16a34a";
                        msg.innerText = "ترجیح زمانی جدید به جدول اضافه شد!";
                        loadRules();
                    } else {
                        msg.style.color = "#ef4444";
                        msg.innerText = "خطا در ذخیره‌سازی.";
                    }
                } catch (e) {
                    msg.style.color = "#ef4444";
                    msg.innerText = "خطا در ارتباط با سرور.";
                }
            }
            async function deleteRule(id) {
                await fetch(`preferences/${id}`, { method: "DELETE" });
                loadRules();
            }
            loadRules();
        </script>
    </body>
    </html>
    """

@app.get("/preferences")
def get_preferences():
    items = []
    for doc in collection.find({"user_id": "default_user"}):
        items.append({
            "id": str(doc["_id"]),
            "days": doc["days"],
            "start_time": doc["start_time"],
            "end_time": doc["end_time"]
        })
    return items

@app.post("/preferences")
def add_preference(rule: PreferenceRule):
    if rule.start_time >= rule.end_time:
        raise HTTPException(status_code=400, detail="Invalid time range")
    res = collection.insert_one({
        "user_id": "default_user",
        "days": rule.days,
        "start_time": rule.start_time,
        "end_time": rule.end_time
    })
    return {"status": "saved", "id": str(res.inserted_id)}

@app.delete("/preferences/{rule_id}")
def delete_preference(rule_id: str):
    collection.delete_one({"_id": ObjectId(rule_id), "user_id": "default_user"})
    return {"status": "deleted"}
EOF
