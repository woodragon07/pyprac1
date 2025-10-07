import api from "../../api/http";

// ✅ 로그인 요청 로직
export const handleLoginSubmit = async (e, form, login, navigate) => {
  e.preventDefault();

  try {
    const res = await api.post("/auth/login", form);
    login(res.data.user, res.data.access_token);
    navigate("/guestbooks");
  } catch (error) {
    alert("로그인 실패! 아이디나 비밀번호를 확인하세요.");
    console.error("로그인 실패:", error);
  }
};
