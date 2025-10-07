import { useState } from "react";
import { useNavigate } from "react-router-dom";
import useAuthStore from "../../store/auth";
import { handleLoginSubmit } from "./LoginLogic";
import "./Login.css";

export default function Login() {
  const [form, setForm] = useState({ username: "", password: "" });
  const { login } = useAuthStore();
  const navigate = useNavigate();

  // ✅ 입력값 변경
  const handleChange = (e) =>
    setForm({ ...form, [e.target.name]: e.target.value });

  // ✅ 로그인 요청 (LoginLogic.js 로 이동)
  const handleSubmit = (e) =>
    handleLoginSubmit(e, form, login, navigate);

  return (
    <div className="login-container">
      <h2>로그인</h2>

      <form onSubmit={handleSubmit} className="login-form">
        <input
          name="username"
          placeholder="아이디"
          value={form.username}
          onChange={handleChange}
        />
        <input
          name="password"
          type="password"
          placeholder="비밀번호"
          value={form.password}
          onChange={handleChange}
        />
        <button type="submit">로그인</button>
      </form>
    </div>
  );
}
