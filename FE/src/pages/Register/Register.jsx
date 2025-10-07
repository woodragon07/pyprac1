import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { handleRegisterSubmit } from "./RegisterLogic";
import "./Register.css";

export default function Register() {
  const [form, setForm] = useState({ username: "", password: "" });
  const navigate = useNavigate();

  // ✅ 입력값 변경
  const handleChange = (e) =>
    setForm({ ...form, [e.target.name]: e.target.value });

  // ✅ 회원가입 요청 로직 실행
  const handleSubmit = (e) =>
    handleRegisterSubmit(e, form, navigate);

  return (
    <div className="register-container">
      <h2>회원가입</h2>

      <form onSubmit={handleSubmit} className="register-form">
        <input
          name="username"
          value={form.username}
          placeholder="아이디"
          onChange={handleChange}
        />
        <input
          name="password"
          type="password"
          value={form.password}
          placeholder="비밀번호"
          onChange={handleChange}
        />
        <button type="submit">회원가입</button>
      </form>
    </div>
  );
}
