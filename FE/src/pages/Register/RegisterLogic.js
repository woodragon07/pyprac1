import api from "../../api/http";

// ✅ 회원가입 요청 로직
export const handleRegisterSubmit = async (e, form, navigate) => {
  e.preventDefault();

  try {
    await api.post("/auth/register", form);
    alert("회원가입 완료! 로그인하세요.");
    navigate("/login");
  } catch (error) {
    console.error("register error status:", error.response?.status);
    console.error("register error data:", error.response?.data);
    alert("회원가입 실패! 콘솔의 서버 응답을 확인하세요.");
  }
};
