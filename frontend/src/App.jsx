import React, { useState, useEffect } from 'react';

const DAYS_EN = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"];
const DAYS_FA = ["یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه", "شنبه"];
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const MONTHS_SHORT = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const HOURS = [
  "09:00", "09:30", "10:00", "10:30", "11:00", "11:30",
  "12:00", "12:30", "13:00", "13:30", "14:00", "14:30",
  "15:00", "15:30", "16:00", "16:30", "17:00", "17:30"
];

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

export default function App() {
  const [activeTab, setActiveTab] = useState("month");
  const [weekOffset, setWeekOffset] = useState(0);
  const [monthOffset, setMonthOffset] = useState(0);
  const [editMode, setEditMode] = useState("weekly"); // "weekly" | "date"
  const [focusedDateStr, setFocusedDateStr] = useState(null);

  const [weeklyStates, setWeeklyStates] = useState({});
  const [dateExceptions, setDateExceptions] = useState({});
  const [savedRules, setSavedRules] = useState([]);
  const [msg, setMsg] = useState({ text: "", color: "#1d63dc" });

  const loadFromDB = async () => {
    try {
      const res = await fetch("preferences");
      const rules = await res.json();
      setSavedRules(rules);

      const nextWeekly = {};
      const nextExc = {};
      rules.forEach((r) => {
        if (r.specific_date) {
          nextExc[`${r.specific_date}|${r.start_time}`] = r.status || "ok";
        } else {
          r.days.forEach((dayName) => {
            const dIdx = DAYS_FA.indexOf(dayName);
            if (dIdx !== -1 && HOURS.includes(r.start_time)) {
              nextWeekly[`${dIdx}-${r.start_time}`] = r.status || "ok";
            }
          });
        }
      });
      setWeeklyStates(nextWeekly);
      setDateExceptions(nextExc);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadFromDB();
  }, []);

  const getEffectiveSlot = (dateStr, dow, time) => {
    const excKey = `${dateStr}|${time}`;
    if (Object.prototype.hasOwnProperty.call(dateExceptions, excKey)) {
      const val = dateExceptions[excKey];
      return { state: val === "clear" ? "" : val, isException: true };
    }
    return { state: weeklyStates[`${dow}-${time}`] || "", isException: false };
  };

  const cycleSlot = (dateStr, dow, time) => {
    const eff = getEffectiveSlot(dateStr, dow, time);
    let nextState = "";
    if (!eff.state) nextState = "ok";
    else if (eff.state === "ok") nextState = "busy";
    else nextState = "";

    if (editMode === "weekly") {
      const nextExc = { ...dateExceptions };
      delete nextExc[`${dateStr}|${time}`];
      setDateExceptions(nextExc);

      const nextW = { ...weeklyStates };
      const wKey = `${dow}-${time}`;
      if (nextState) nextW[wKey] = nextState;
      else delete nextW[wKey];
      setWeeklyStates(nextW);
    } else {
      setDateExceptions({
        ...dateExceptions,
        [`${dateStr}|${time}`]: nextState || "clear"
      });
    }
  };

  const toggleAllTime = (dateStr, dow) => {
    let okAll = true, busyAll = true;
    HOURS.forEach((t) => {
      const eff = getEffectiveSlot(dateStr, dow, t);
      if (eff.state !== "ok") okAll = false;
      if (eff.state !== "busy") busyAll = false;
    });

    let nextState = "";
    if (!okAll && !busyAll) nextState = "ok";
    else if (okAll) nextState = "busy";
    else nextState = "";

    const nextW = { ...weeklyStates };
    const nextExc = { ...dateExceptions };

    HOURS.forEach((t) => {
      if (editMode === "weekly") {
        delete nextExc[`${dateStr}|${t}`];
        const wKey = `${dow}-${t}`;
        if (nextState) nextW[wKey] = nextState;
        else delete nextW[wKey];
      } else {
        nextExc[`${dateStr}|${t}`] = nextState || "clear";
      }
    });

    setWeeklyStates(nextW);
    setDateExceptions(nextExc);
  };

  const jumpToWeek = (y, m, d) => {
    const clicked = new Date(y, m, d);
    setFocusedDateStr(toISODate(clicked));
    const todaySun = getSunday(0);
    const clickedSun = new Date(clicked);
    clickedSun.setDate(clicked.getDate() - clicked.getDay());
    setWeekOffset(Math.round((clickedSun - todaySun) / (1000 * 60 * 60 * 24)));
    setActiveTab("week");
  };

  const saveSelections = async () => {
    setMsg({ text: "Saving to cloud database...", color: "#1d63dc" });
    try {
      for (const old of savedRules) {
        await fetch(`preferences/${old.id}`, { method: "DELETE" });
      }
      for (const [key, st] of Object.entries(weeklyStates)) {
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
      for (const [excKey, st] of Object.entries(dateExceptions)) {
        const [dStr, time] = excKey.split("|");
        const dow = new Date(`${dStr}T00:00:00`).getDay();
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
      setMsg({ text: "Saved successfully!", color: "#16a34a" });
      await loadFromDB();
    } catch (e) {
      setMsg({ text: "Error saving selections.", color: "#dc2626" });
    }
  };

  const deleteRule = async (id) => {
    await fetch(`preferences/${id}`, { method: "DELETE" });
    await loadFromDB();
  };

  const clearSelections = () => {
    setWeeklyStates({});
    setDateExceptions({});
  };

  // Month calculation
  const now = new Date();
  const targetMonth = new Date(now.getFullYear(), now.getMonth() + monthOffset, 1);
  const mYear = targetMonth.getFullYear();
  const mIndex = targetMonth.getMonth();
  const firstDay = new Date(mYear, mIndex, 1).getDay();
  const daysInMonth = new Date(mYear, mIndex + 1, 0).getDate();

  // Week calculation
  const startSun = getSunday(weekOffset);
  const endSat = new Date(startSun);
  endSat.setDate(startSun.getDate() + 6);
  const weekDates = Array.from({ length: 7 }, (_, i) => {
    const d = new Date(startSun);
    d.setDate(startSun.getDate() + i);
    return { obj: d, iso: toISODate(d), dow: i };
  });

  return (
    <div className="container">
      <div className="top-header">
        <h1>What are the options?</h1>
        <div className="hint-bar">
          <span className="legend-item"><span className="dot-ok"></span> 1st Click: OK (✓)</span>
          <span className="legend-item"><span className="dot-busy"></span> 2nd Click: Busy</span>
          <span>3rd Click: Clear</span>
          <span style={{ color: "#d97706", fontWeight: 600 }}>■ Orange border = Specific Date Exception</span>
        </div>
        <div className="tabs">
          <div className={`tab ${activeTab === "month" ? "active" : ""}`} onClick={() => setActiveTab("month")}>Month</div>
          <div className={`tab ${activeTab === "week" ? "active" : ""}`} onClick={() => setActiveTab("week")}>Week</div>
          <div className={`tab ${activeTab === "text" ? "active" : ""}`} onClick={() => setActiveTab("text")}>Text</div>
        </div>
      </div>

      {activeTab === "month" && (
        <div>
          <div className="nav-bar">
            <button className="nav-btn" onClick={() => setMonthOffset(monthOffset - 1)}>&#8249;</button>
            <div className="nav-title">{MONTHS[mIndex]} {mYear}</div>
            <button className="nav-btn" onClick={() => setMonthOffset(monthOffset + 1)}>&#8250;</button>
          </div>
          <div className="month-grid">
            {DAYS_EN.map((d) => <div key={d} className="month-head">{d}</div>)}
            {Array.from({ length: firstDay }).map((_, idx) => <div key={`empty-${idx}`} className="month-cell other-month" />)}
            {Array.from({ length: daysInMonth }, (_, idx) => {
              const day = idx + 1;
              const dObj = new Date(mYear, mIndex, day);
              const dow = dObj.getDay();
              const dStr = toISODate(dObj);
              let okCount = 0, busyCount = 0, hasExc = false;

              HOURS.forEach((t) => {
                const eff = getEffectiveSlot(dStr, dow, t);
                if (eff.state === "ok") okCount++;
                if (eff.state === "busy") busyCount++;
                if (eff.isException) hasExc = true;
              });

              return (
                <div key={day} className="month-cell" onClick={() => jumpToWeek(mYear, mIndex, day)}>
                  <div className="month-num">{day}</div>
                  {okCount === HOURS.length && <span className="m-pill ok">✓ All time OK</span>}
                  {okCount > 0 && okCount < HOURS.length && <span className="m-pill ok">✓ {okCount} OK</span>}
                  {busyCount === HOURS.length && <span className="m-pill busy">All time Busy</span>}
                  {busyCount > 0 && busyCount < HOURS.length && <span className="m-pill busy">{busyCount} Busy</span>}
                  {hasExc && <span className="m-pill exc">Custom Date</span>}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {activeTab === "week" && (
        <div>
          <div className="mode-bar">
            <span style={{ fontWeight: 600, color: "#1e3a8a" }}>Apply clicks as:</span>
            <button
              type="button"
              className={`mode-pill ${editMode === "weekly" ? "active" : ""}`}
              onClick={() => setEditMode("weekly")}
            >
              Weekly Rule (Every week)
            </button>
            <button
              type="button"
              className={`mode-pill ${editMode === "date" ? "active" : ""}`}
              onClick={() => setEditMode("date")}
            >
              Specific Date Exception (Only that date)
            </button>
          </div>
          <div className="nav-bar">
            <button className="nav-btn" onClick={() => setWeekOffset(weekOffset - 7)}>&#8249;</button>
            <div className="nav-title">
              {MONTHS_SHORT[startSun.getMonth()]} {startSun.getDate()} – {MONTHS_SHORT[endSat.getMonth()]} {endSat.getDate()}, {endSat.getFullYear()}
            </div>
            <button className="nav-btn" onClick={() => setWeekOffset(weekOffset + 7)}>&#8250;</button>
          </div>
          <div className="calendar-wrap">
            <table className="cal-table">
              <thead>
                <tr>
                  <th />
                  {weekDates.map((wd) => (
                    <th key={wd.iso} className={wd.iso === focusedDateStr ? "focused-col" : ""}>
                      <div className="th-month">{MONTHS_SHORT[wd.obj.getMonth()]}</div>
                      <div className="th-num">{wd.obj.getDate()}</div>
                      <div className="th-day">{DAYS_EN[wd.dow]}</div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr className="all-time-row">
                  <td>All time</td>
                  {weekDates.map((wd) => {
                    let okAll = true, busyAll = true;
                    HOURS.forEach((t) => {
                      const eff = getEffectiveSlot(wd.iso, wd.dow, t);
                      if (eff.state !== "ok") okAll = false;
                      if (eff.state !== "busy") busyAll = false;
                    });
                    const cls = okAll ? "ok" : (busyAll ? "busy" : "");
                    const label = okAll ? "✓ All OK" : (busyAll ? "All Busy" : "All time");
                    return (
                      <td key={wd.iso}>
                        <div className={`all-time-btn ${cls}`} onClick={() => toggleAllTime(wd.iso, wd.dow)}>
                          {label}
                        </div>
                      </td>
                    );
                  })}
                </tr>
                {HOURS.map((time) => (
                  <tr key={time} className={`slot-row ${time.endsWith(":30") ? "hour-start" : ""}`}>
                    <td className="time-label">{format12h(time)}</td>
                    {weekDates.map((wd) => {
                      const eff = getEffectiveSlot(wd.iso, wd.dow, time);
                      return (
                        <td key={`${wd.iso}-${time}`} className={wd.iso === focusedDateStr ? "focused-col" : ""}>
                          <div
                            className={`cell-slot ${eff.state} ${eff.isException ? "is-exception" : ""}`}
                            onClick={() => cycleSlot(wd.iso, wd.dow, time)}
                          />
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {activeTab === "text" && (
        <div className="text-view">
          {savedRules.length === 0 ? (
            <p style={{ color: "#64748b", textAlign: "center" }}>No saved rules or exceptions yet.</p>
          ) : (
            savedRules.map((r) => (
              <div key={r.id} className="rule-item">
                <div>
                  {r.status === "busy" ? (
                    <span className="badge-busy">Busy</span>
                  ) : r.status === "clear" ? (
                    <span className="badge-exc">Cleared Exception</span>
                  ) : (
                    <span className="badge-ok">OK (✓)</span>
                  )}
                  {" "}
                  {r.specific_date ? (
                    <span className="badge-exc">Date: {r.specific_date}</span>
                  ) : (
                    <strong>Every {r.days.join(", ")}</strong>
                  )}
                  {" | "}
                  {r.start_time} - {r.end_time}
                </div>
                <button className="del-mini" onClick={() => deleteRule(r.id)}>Delete</button>
              </div>
            ))
          )}
        </div>
      )}

      <div className="footer-bar">
        <div style={{ display: "flex", gap: "10px" }}>
          <button className="save-btn" onClick={saveSelections}>Save Calendar Status</button>
          <button className="clear-btn" onClick={clearSelections}>Clear All</button>
        </div>
        <div style={{ fontSize: "13px", fontWeight: 600, color: msg.color }}>{msg.text}</div>
      </div>
    </div>
  );
}
