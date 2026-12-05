import React, { useState, useEffect } from "react";

function App() {
  const [selectedTime, setSelectedTime] = useState("morning");
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetch("http://localhost:8000/preference")
      .then((res) => res.json())
      .then((data) => setSelectedTime(data.preferred_time))
      .catch((err) => console.error("خطا در دریافت اطلاعات:", err));
  }, []);

  const handleSave = async (e) => {
    e.preventDefault();
    setMessage("در حال ذخیره...");
    try {
      const response = await fetch("http://localhost:8000/preference", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ preferred_time: selectedTime }),
      });
      if (response.ok) {
        setMessage("ترجیح زمانی شما با موفقیت در دیتابیس ذخیره شد!");
      }
    } catch (error) {
      setMessage("خطا در اتصال به سرور!");
    }
  };

  return (
    <div style={{ maxWidth: "400px", margin: "60px auto", fontFamily: "Tahoma", direction: "rtl", padding: "20px", border: "1px solid #ddd", borderRadius: "8px" }}>
      <h3>تنظیمات ترجیح زمانی جلسات</h3>
      <form onSubmit={handleSave}>
        <label>بازه زمانی دلخواه خود را انتخاب کنید:</label>
        <select
          value={selectedTime}
          onChange={(e) => setSelectedTime(e.target.value)}
          style={{ width: "100%", padding: "10px", margin: "15px 0", fontSize: "14px" }}
        >
          <option value="morning">صبح (۸ تا ۱۲)</option>
          <option value="afternoon">بعدازظهر (۱۲ تا ۱۶)</option>
          <option value="evening">عصر (۱۶ تا ۲۰)</option>
        </select>
        <button type="submit" style={{ width: "100%", padding: "10px", backgroundColor: "#007bff", color: "white", border: "none", borderRadius: "4px", cursor: "pointer", fontSize: "15px" }}>
          ذخیره ترجیح
        </button>
      </form>
      {message && <p style={{ color: "green", marginTop: "15px", textAlign: "center" }}>{message}</p>}
    </div>
  );
}

export default App;
