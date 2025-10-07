import { Navigate } from "react-router-dom";
import useAuthStore from "../store/auth";

export default function ProtectedRoute({ children }) {
  const { accessToken } = useAuthStore();

  // ✅ 토큰 없으면 로그인 페이지로 이동
  if (!accessToken) {
    return <Navigate to="/login" replace />;
  }

  return children;
}
