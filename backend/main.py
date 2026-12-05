from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
from typing import Optional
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
    status: Optional[str] = "ok"
    specific_date: Optional[str] = None  # YYYY-MM-DD for date-specific exceptions

@app.get("/", response_class=HTMLResponse)
def read_root():
    return """
    <!DOCTYPE html>
    <html lang="en" dir="ltr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>What are the options?</title>
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                background: #f8fafc;
                color: #334155;
                padding: 24px 12px;
            }
            .container {
                max-width: 940px;
                margin: 0 auto;
                background: #ffffff;
                border-radius: 12px;
                box-shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
                border: 1px solid #e2e8f0;
                overflow: hidden;
            }
            .top-header {
                text-align: center;
                padding: 24px 20px 14px;
            }
            .top-header h1 {
                font-size: 24px;
                font-weight: 500;
                color: #334155;
                margin-bottom: 8px;
            }
            .hint-bar {
                font-size: 13px;
                color: #64748b;
                margin-bottom: 16px;
                display: flex;
                justify-content: center;
                align-items: center;
                gap: 16px;
                flex-wrap: wrap;
            }
            .legend-item { display: inline-flex; align-items: center; gap: 6px; }
            .dot-ok { width: 14px; height: 14px; border-radius: 4px; background: #1d63dc; display: inline-block; }
            .dot-busy { width: 14px; height: 14px; border-radius: 4px; background: #cfe2ff; display: inline-block; }
            .tabs { display: inline-flex; gap: 28px; }
            .tab {
                font-size: 14px;
                font-weight: 600;
                color: #64748b;
                padding-bottom: 8px;
                cursor: pointer;
                border-bottom: 3px solid transparent;
                transition: all 0.15s;
            }
            .tab.active {
                color: #2563eb;
                border-bottom-color: #2563eb;
            }
            .mode-bar {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 12px;
                padding: 10px 16px;
                background: #eff6ff;
                border-top: 1px solid #dbeafe;
                font-size: 13px;
                flex-wrap: wrap;
            }
            .mode-pill {
                padding: 6px 14px;
                border-radius: 20px;
                border: 1px solid #93c5fd;
                background: #ffffff;
                color: #1e40af;
                cursor: pointer;
                font-weight: 600;
                font-size: 12px;
                transition: all 0.15s;
            }
            .mode-pill.active {
                background: #1d63dc;
                color: #ffffff;
                border-color: #1d63dc;
            }
            .nav-bar {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 12px 20px;
                border-top: 1px solid #e2e8f0;
                border-bottom: 1px solid #e2e8f0;
                background: #ffffff;
            }
            .nav-btn {
                width: 34px;
                height: 34px;
                border-radius: 50%;
                border: 1px solid #93c5fd;
                background: #ffffff;
                color: #2563eb;
                font-size: 16px;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            .nav-btn:hover { background: #eff6ff; }
            .nav-title { font-size: 15px; font-weight: 600; color: #334155; }
            .calendar-wrap { overflow-x: auto; }
            .cal-table {
                width: 100%;
                border-collapse: collapse;
                min-width: 700px;
                user-select: none;
            }
            .cal-table th {
                padding: 10px 4px;
                border-bottom: 1px solid #e2e8f0;
                border-left: 1px solid #e2e8f0;
                font-weight: normal;
                text-align: center;
                background: #ffffff;
            }
            .cal-table th:first-child { width: 82px; border-left: none; }
            .cal-table th.focused-col { background: #eff6ff; }
            .th-month { font-size: 11px; color: #64748b; }
            .th-num { font-size: 18px; font-weight: 700; color: #1e293b; line-height: 1.25; }
            .th-day { font-size: 10px; font-weight: 600; color: #64748b; letter-spacing: 0.4px; }
            .all-time-row td {
                height: 34px;
                border-bottom: 2px solid #cbd5e1;
                border-left: 1px solid #e2e8f0;
                padding: 2px 3px;
                background: #f8fafc;
            }
            .all-time-row td:first-child {
                border-left: none;
                font-size: 11px;
                font-weight: 700;
                color: #1e40af;
                text-align: right;
                padding-right: 10px;
            }
            .all-time-btn {
                width: 100%;
                height: 100%;
                border-radius: 5px;
                border: 1px dashed #93c5fd;
                background: #ffffff;
                color: #2563eb;
                font-size: 11px;
                font-weight: 600;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: all 0.12s;
            }
            .all-time-btn:hover { background: #eff6ff; }
            .all-time-btn.ok { background: #1d63dc; color: #fff; border-style: solid; }
            .all-time-btn.busy { background: #cfe2ff; color: #1e3a8a; border-style: solid; }

            .slot-row td {
                height: 34px;
                border-bottom: 1px solid #f1f5f9;
                border-left: 1px solid #e2e8f0;
                padding: 2px 3px;
                position: relative;
            }
            .slot-row td.focused-col { background: #f8fbff; }
            .slot-row.hour-start td { border-bottom: 1px solid #e2e8f0; }
            .time-label {
                border-left: none !important;
                text-align: right;
                padding-right: 10px !important;
                font-size: 11px;
                color: #64748b;
                vertical-align: top;
                transform: translateY(-7px);
            }
            .cell-slot {
                width: 100%;
                height: 100%;
                border-radius: 5px;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                position: relative;
                transition: background 0.12s;
            }
            .cell-slot:hover { background: #f1f5f9; }
            .cell-slot.ok {
                background: #1d63dc;
                color: #ffffff;
                box-shadow: 0 1px 3px rgba(29, 99, 220, 0.35);
            }
            .cell-slot.ok::after { content: "✓"; font-size: 17px; font-weight: 800; }
            .cell-slot.busy {
                background: #cfe2ff;
                color: #ffffff;
                font-size: 12px;
                font-weight: 700;
            }
            .cell-slot.busy::after { content: "Busy"; }
            .cell-slot.is-exception {
                outline: 2px solid #f59e0b;
                outline-offset: -2px;
            }

            /* Month Grid Styles */
            .month-grid {
                display: grid;
                grid-template-columns: repeat(7, 1fr);
                border-top: 1px solid #e2e8f0;
            }
            .month-head {
                text-align: center;
                padding: 10px 4px;
                font-size: 11px;
                font-weight: 700;
                color: #64748b;
                border-bottom: 1px solid #e2e8f0;
                border-left: 1px solid #e2e8f0;
                background: #f8fafc;
            }
            .month-cell {
                min-height: 92px;
                padding: 8px;
                border-bottom: 1px solid #e2e8f0;
                border-left: 1px solid #e2e8f0;
                cursor: pointer;
                transition: background 0.15s;
            }
            .month-cell:hover { background: #eff6ff; }
            .month-cell.other-month { background: #fafafa; color: #cbd5e1; cursor: default; }
            .month-num { font-size: 14px; font-weight: 600; margin-bottom: 6px; }
            .m-pill {
                display: block;
                font-size: 11px;
                padding: 2px 6px;
                border-radius: 4px;
                margin-bottom: 3px;
                font-weight: 600;
            }
            .m-pill.ok { background: #1d63dc; color: #fff; }
            .m-pill.busy { background: #cfe2ff; color: #1e3a8a; }
            .m-pill.exc { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }

            .footer-bar {
                padding: 16px 20px;
                background: #f8fafc;
                border-top: 1px solid #e2e8f0;
                display: flex;
                align-items: center;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 12px;
            }
            .save-btn {
                background: #1d63dc;
                color: #ffffff;
                border: none;
                padding: 10px 22px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
            }
            .save-btn:hover { background: #1e40af; }
            .clear-btn {
                background: #ffffff;
                color: #64748b;
                border: 1px solid #cbd5e1;
                padding: 9px 16px;
                border-radius: 8px;
                font-size: 13px;
                cursor: pointer;
            }
            #msg { font-size: 13px; font-weight: 600; }
            .text-view { padding: 20px; display: none; }
            .rule-item {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 10px 14px;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                margin-bottom: 8px;
                font-size: 13px;
            }
            .badge-ok { background: #dbeafe; color: #1d4ed8; padding: 2px 8px; border-radius: 5px; font-weight: 600; }
            .badge-busy { background: #e2e8f0; color: #475569; padding: 2px 8px; border-radius: 5px; font-weight: 600; }
            .badge-exc { background: #fef3c7; color: #92400e; padding: 2px 8px; border-radius: 5px; font-weight: 600; }
            .del-mini {
                background: #fee2e2;
                color: #dc2626;
                border: none;
                padding: 4px 10px;
                border-radius: 6px;
                cursor: pointer;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="top-header">
                <h1>What are the options?</h1>
                <div class="hint-bar">
                    <span class="legend-item"><span class="dot-ok"></span> 1st Click: OK (✓)</span>
                    <span class="legend-item"><span class="dot-busy"></span> 2nd Click: Busy</span>
                    <span>3rd Click: Clear</span>
                    <span style="color:#d97706; font-weight:600;">■ Orange border = Specific Date Exception</span>
                </div>
                <div class="tabs">
                    <div class="tab active" id="tabMonth" onclick="switchTab('month', this)">Month</div>
                    <div class="tab" id="tabWeek" onclick="switchTab('week', this)">Week</div>
                    <div class="tab" id="tabText" onclick="switchTab('text', this)">Text</div>
                </div>
            </div>

            <div id="monthView">
                <div class="nav-bar">
                    <button class="nav-btn" onclick="changeMonth(-1)">&#8249;</button>
                    <div class="nav-title" id="monthTitleLabel"></div>
                    <button class="nav-btn" onclick="changeMonth(1)">&#8250;</button>
                </div>
                <div class="month-grid" id="monthGrid"></div>
            </div>

            <div id="weekView" style="display:none;">
                <div class="mode-bar">
                    <span style="font-weight:600; color:#1e3a8a;">Apply clicks as:</span>
                    <button type="button" class="mode-pill active" id="modeWeeklyBtn" onclick="setEditMode('weekly')">Weekly Rule (Every week)</button>
                    <button type="button" class="mode-pill" id="modeDateBtn" onclick="setEditMode('date')">Specific Date Exception (Only that date)</button>
                </div>
                <div class="nav-bar">
                    <button class="nav-btn" onclick="changeWeek(-7)">&#8249;</button>
                    <div class="nav-title" id="weekRangeLabel"></div>
                    <button class="nav-btn" onclick="changeWeek(7)">&#8250;</button>
                </div>
                <div class="calendar-wrap">
                    <table class="cal-table" id="calTable"></table>
                </div>
            </div>

            <div id="textView" class="text-view"></div>

            <div class="footer-bar">
                <div style="display:flex; gap:10px;">
                    <button class="save-btn" onclick="saveSelections()">Save Calendar Status</button>
                    <button class="clear-btn" onclick="clearSelections()">Clear All</button>
                </div>
                <div id="msg"></div>
            </div>
        </div>

        <script>
            const DAYS_EN = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];
            const DAYS_FA = ["یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه", "شنبه"];
            const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
            const MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
            const HOURS = [
                "09:00", "09:30", "10:00", "10:30", "11:00", "11:30",
                "12:00", "12:30", "13:00", "13:30", "14:00", "14:30",
                "15:00", "15:30", "16:00", "16:30", "17:00", "17:30"
            ];

            let weekOffset = 0;
            let monthOffset = 0;
            let editMode = "weekly"; // "weekly" | "date"
            let focusedDateStr = null;

            // Weekly rules: key = "dIdx-HH:MM" -> "ok" | "busy"
            let weeklyStates = new Map();
            // Date exceptions: key = "YYYY-MM-DD|HH:MM" -> "ok" | "busy" | "clear"
            let dateExceptions = new Map();
            let savedRules = [];

            function toISODate(d) {
                const y = d.getFullYear();
                const m = String(d.getMonth() + 1).padStart(2, "0");
                const day = String(d.getDate()).padStart(2, "0");
                return `${y}-${m}-${day}`;
            }

            function getSunday(offsetDays) {
                const d = new Date();
                d.setDate(d.getDate() - d.getDay() + offsetDays);
                return d;
            }

            function format12h(hhmm) {
                const [hStr, mStr] = hhmm.split(":");
                if (mStr !== "00") return "";
                let h = parseInt(hStr, 10);
                const ampm = h >= 12 ? "PM" : "AM";
                h = h % 12 || 12;
                return `${h}:00 ${ampm}`;
            }

            function add30Min(hhmm) {
                let [h, m] = hhmm.split(":").map(Number);
                m += 30;
                if (m >= 60) { h += 1; m = 0; }
                return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}`;
            }

            function setEditMode(mode) {
                editMode = mode;
                document.getElementById("modeWeeklyBtn").classList.toggle("active", mode === "weekly");
                document.getElementById("modeDateBtn").classList.toggle("active", mode === "date");
            }

            function getEffectiveSlot(dateStr, dow, time) {
                const excKey = `${dateStr}|${time}`;
                if (dateExceptions.has(excKey)) {
                    const val = dateExceptions.get(excKey);
                    return { state: val === "clear" ? "" : val, isException: true };
                }
                const wVal = weeklyStates.get(`${dow}-${time}`) || "";
                return { state: wVal, isException: false };
            }

            function renderMonth() {
                const now = new Date();
                const target = new Date(now.getFullYear(), now.getMonth() + monthOffset, 1);
                const year = target.getFullYear();
                const month = target.getMonth();

                document.getElementById("monthTitleLabel").innerText = `${MONTHS[month]} ${year}`;

                const firstDay = new Date(year, month, 1).getDay();
                const daysInMonth = new Date(year, month + 1, 0).getDate();

                let html = DAYS_EN.map(d => `<div class="month-head">${d}</div>`).join("");

                for (let i = 0; i < firstDay; i++) {
                    html += `<div class="month-cell other-month"></div>`;
                }

                for (let day = 1; day <= daysInMonth; day++) {
                    const dObj = new Date(year, month, day);
                    const dow = dObj.getDay();
                    const dStr = toISODate(dObj);
                    let okCount = 0, busyCount = 0, hasExc = false;

                    HOURS.forEach(t => {
                        const eff = getEffectiveSlot(dStr, dow, t);
                        if (eff.state === "ok") okCount++;
                        if (eff.state === "busy") busyCount++;
                        if (eff.isException) hasExc = true;
                    });

                    let badges = "";
                    if (okCount === HOURS.length) badges += `<span class="m-pill ok">✓ All time OK</span>`;
                    else if (okCount > 0) badges += `<span class="m-pill ok">✓ ${okCount} OK</span>`;

                    if (busyCount === HOURS.length) badges += `<span class="m-pill busy">All time Busy</span>`;
                    else if (busyCount > 0) badges += `<span class="m-pill busy">${busyCount} Busy</span>`;

                    if (hasExc) badges += `<span class="m-pill exc">Custom Date</span>`;

                    html += `
                        <div class="month-cell" onclick="jumpToWeek(${year}, ${month}, ${day})">
                            <div class="month-num">${day}</div>
                            ${badges}
                        </div>`;
                }
                document.getElementById("monthGrid").innerHTML = html;
            }

            function jumpToWeek(y, m, d) {
                const clicked = new Date(y, m, d);
                focusedDateStr = toISODate(clicked);
                const todaySun = getSunday(0);
                const clickedSun = new Date(clicked);
                clickedSun.setDate(clicked.getDate() - clicked.getDay());
                weekOffset = Math.round((clickedSun - todaySun) / (1000 * 60 * 60 * 24));
                switchTab("week", document.getElementById("tabWeek"));
            }

            function renderCalendar() {
                const startSun = getSunday(weekOffset);
                const endSat = new Date(startSun);
                endSat.setDate(startSun.getDate() + 6);

                document.getElementById("weekRangeLabel").innerText =
                    `${MONTHS_SHORT[startSun.getMonth()]} ${startSun.getDate()} – ${MONTHS_SHORT[endSat.getMonth()]} ${endSat.getDate()}, ${endSat.getFullYear()}`;

                const weekDates = [];
                for (let i = 0; i < 7; i++) {
                    const d = new Date(startSun);
                    d.setDate(startSun.getDate() + i);
                    weekDates.push({ obj: d, iso: toISODate(d), dow: i });
                }

                let headerHtml = `<thead><tr><th></th>`;
                weekDates.forEach(wd => {
                    const isFocused = wd.iso === focusedDateStr ? "focused-col" : "";
                    headerHtml += `
                        <th class="${isFocused}">
                            <div class="th-month">${MONTHS_SHORT[wd.obj.getMonth()]}</div>
                            <div class="th-num">${wd.obj.getDate()}</div>
                            <div class="th-day">${DAYS_EN[wd.dow]}</div>
                        </th>`;
                });
                headerHtml += `</tr></thead><tbody>`;

                // All time row
                headerHtml += `<tr class="all-time-row"><td>All time</td>`;
                weekDates.forEach(wd => {
                    let okAll = true, busyAll = true;
                    HOURS.forEach(t => {
                        const eff = getEffectiveSlot(wd.iso, wd.dow, t);
                        if (eff.state !== "ok") okAll = false;
                        if (eff.state !== "busy") busyAll = false;
                    });
                    const cls = okAll ? "ok" : (busyAll ? "busy" : "");
                    const label = okAll ? "✓ All OK" : (busyAll ? "All Busy" : "All time");
                    headerHtml += `<td><div class="all-time-btn ${cls}" onclick="toggleAllTime('${wd.iso}', ${wd.dow})">${label}</div></td>`;
                });
                headerHtml += `</tr>`;

                HOURS.forEach(time => {
                    const isHalf = time.endsWith(":30");
                    headerHtml += `<tr class="slot-row ${isHalf ? 'hour-start' : ''}">`;
                    headerHtml += `<td class="time-label">${format12h(time)}</td>`;
                    weekDates.forEach(wd => {
                        const eff = getEffectiveSlot(wd.iso, wd.dow, time);
                        const excCls = eff.isException ? "is-exception" : "";
                        const isFocused = wd.iso === focusedDateStr ? "focused-col" : "";
                        headerHtml += `<td class="${isFocused}"><div class="cell-slot ${eff.state} ${excCls}" onclick="cycleSlot('${wd.iso}', ${wd.dow}, '${time}')"></div></td>`;
                    });
                    headerHtml += `</tr>`;
                });
                headerHtml += `</tbody>`;
                document.getElementById("calTable").innerHTML = headerHtml;
            }

            function cycleSlot(dateStr, dow, time) {
                const eff = getEffectiveSlot(dateStr, dow, time);
                let nextState = "";
                if (!eff.state) nextState = "ok";
                else if (eff.state === "ok") nextState = "busy";
                else nextState = "";

                if (editMode === "weekly") {
                    // Remove specific exception on this slot if user edits weekly rule directly
                    dateExceptions.delete(`${dateStr}|${time}`);
                    const wKey = `${dow}-${time}`;
                    if (nextState) weeklyStates.set(wKey, nextState);
                    else weeklyStates.delete(wKey);
                } else {
                    const excKey = `${dateStr}|${time}`;
                    dateExceptions.set(excKey, nextState || "clear");
                }
                renderCalendar();
            }

            function toggleAllTime(dateStr, dow) {
                let okAll = true, busyAll = true;
                HOURS.forEach(t => {
                    const eff = getEffectiveSlot(dateStr, dow, t);
                    if (eff.state !== "ok") okAll = false;
                    if (eff.state !== "busy") busyAll = false;
                });

                let nextState = "";
                if (!okAll && !busyAll) nextState = "ok";
                else if (okAll) nextState = "busy";
                else nextState = "";

                HOURS.forEach(t => {
                    if (editMode === "weekly") {
                        dateExceptions.delete(`${dateStr}|${t}`);
                        const wKey = `${dow}-${t}`;
                        if (nextState) weeklyStates.set(wKey, nextState);
                        else weeklyStates.delete(wKey);
                    } else {
                        dateExceptions.set(`${dateStr}|${t}`, nextState || "clear");
                    }
                });
                renderCalendar();
            }

            function changeWeek(delta) { weekOffset += delta; renderCalendar(); }
            function changeMonth(delta) { monthOffset += delta; renderMonth(); }

            function clearSelections() {
                weeklyStates.clear();
                dateExceptions.clear();
                renderCalendar();
                renderMonth();
            }

            function switchTab(mode, el) {
                document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
                el.classList.add("active");
                document.getElementById("monthView").style.display = mode === "month" ? "block" : "none";
                document.getElementById("weekView").style.display = mode === "week" ? "block" : "none";
                document.getElementById("textView").style.display = mode === "text" ? "block" : "none";
                if (mode === "month") renderMonth();
                if (mode === "week") renderCalendar();
                if (mode === "text") renderTextView();
            }

            function renderTextView() {
                const tv = document.getElementById("textView");
                if (!savedRules.length) {
                    tv.innerHTML = "<p style='color:#64748b; text-align:center;'>No saved rules or exceptions yet.</p>";
                    return;
                }
                tv.innerHTML = savedRules.map(r => {
                    const badge = r.status === "busy"
                        ? '<span class="badge-busy">Busy</span>'
                        : (r.status === "clear" ? '<span class="badge-exc">Cleared Exception</span>' : '<span class="badge-ok">OK (✓)</span>');
                    const scope = r.specific_date
                        ? `<span class="badge-exc">Date: ${r.specific_date}</span>`
                        : `<strong>Every ${r.days.join(", ")}</strong>`;
                    return `
                        <div class="rule-item">
                            <div>${badge} &nbsp; ${scope} &nbsp;|&nbsp; ${r.start_time} - ${r.end_time}</div>
                            <button class="del-mini" onclick="deleteRule('${r.id}')">Delete</button>
                        </div>
                    `;
                }).join("");
            }

            async function loadFromDB() {
                try {
                    const res = await fetch("preferences");
                    savedRules = await res.json();
                    weeklyStates.clear();
                    dateExceptions.clear();
                    savedRules.forEach(r => {
                        if (r.specific_date) {
                            dateExceptions.set(`${r.specific_date}|${r.start_time}`, r.status || "ok");
                        } else {
                            r.days.forEach(dayName => {
                                const dIdx = DAYS_FA.indexOf(dayName);
                                if (dIdx !== -1 && HOURS.includes(r.start_time)) {
                                    weeklyStates.set(`${dIdx}-${r.start_time}`, r.status || "ok");
                                }
                            });
                        }
                    });
                    renderMonth();
                    renderCalendar();
                    renderTextView();
                } catch (e) { console.error(e); }
            }

            async function saveSelections() {
                const msg = document.getElementById("msg");
                msg.style.color = "#1d63dc";
                msg.innerText = "Saving to cloud database...";
                try {
                    for (const old of savedRules) {
                        await fetch(`preferences/${old.id}`, { method: "DELETE" });
                    }
                    for (const [key, st] of weeklyStates.entries()) {
                        const [dIdxStr, time] = key.split("-");
                        const dayFa = DAYS_FA[parseInt(dIdxStr, 10)];
                        await fetch("preferences", {
                            method: "POST",
                            headers: { "Content-Type": "application/json" },
                            body: JSON.stringify({
                                days: [dayFa],
                                start_time: time,
                                end_time: add30Min(time),
                                status: st,
                                specific_date: null
                            })
                        });
                    }
                    for (const [excKey, st] of dateExceptions.entries()) {
                        const [dStr, time] = excKey.split("|");
                        const dow = new Date(dStr + "T00:00:00").getDay();
                        await fetch("preferences", {
                            method: "POST",
                            headers: { "Content-Type": "application/json" },
                            body: JSON.stringify({
                                days: [DAYS_FA[dow]],
                                start_time: time,
                                end_time: add30Min(time),
                                status: st,
                                specific_date: dStr
                            })
                        });
                    }
                    msg.style.color = "#16a34a";
                    msg.innerText = "Saved successfully!";
                    await loadFromDB();
                } catch (e) {
                    msg.style.color = "#dc2626";
                    msg.innerText = "Error saving selections.";
                }
            }

            async function deleteRule(id) {
                await fetch(`preferences/${id}`, { method: "DELETE" });
                await loadFromDB();
            }

            loadFromDB();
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
            "end_time": doc["end_time"],
            "status": doc.get("status", "ok"),
            "specific_date": doc.get("specific_date")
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
        "end_time": rule.end_time,
        "status": rule.status or "ok",
        "specific_date": rule.specific_date
    })
    return {"status": "saved", "id": str(res.inserted_id)}

@app.delete("/preferences/{rule_id}")
def delete_preference(rule_id: str):
    collection.delete_one({"_id": ObjectId(rule_id), "user_id": "default_user"})
    return {"status": "deleted"}
