// ✅ Zustand 라이브러리에서 create 함수 불러오기
// Zustand는 React에서 전역 상태(로그인 상태 등)를 관리하는 경량 라이브러리야.
import { create } from "zustand";

// ✅ useAuthStore: 앱 전체에서 로그인 상태를 관리하는 “전역 스토어(Store)” 생성
const useAuthStore = create((set) => ({
  // 🔹 로그인한 사용자 정보 (예: 이름, 이메일 등)
  //   - 기본값: null → 아직 로그인 안 됨
  user: null,

  // 🔹 로그인 시 발급받은 access_token (JWT 등)
  //   - 새로고침해도 유지되게 localStorage에서 먼저 읽어옴
  //   - localStorage에 없으면 null
  accessToken: localStorage.getItem("access_token") || null,

  // ✅ 로그인 성공 시 실행되는 함수
  // user: 서버에서 받은 사용자 정보, token: 액세스 토큰
  login: (user, token) => {
    // 1️⃣ 토큰을 localStorage에 저장 (새로고침해도 남게)
    localStorage.setItem("access_token", token);

    // 2️⃣ Zustand 전역 상태를 업데이트 (현재 로그인된 사용자, 토큰 저장)
    set({ user, accessToken: token });
  },

  // ✅ 로그아웃 시 실행되는 함수
  logout: () => {
    // 1️⃣ 저장된 토큰 제거 (브라우저에서 완전히 삭제)
    localStorage.removeItem("access_token");

    // 2️⃣ 전역 상태 초기화 (로그아웃 상태로 변경)
    set({ user: null, accessToken: null });
  },
}));

// ✅ 다른 컴포넌트에서 이 상태를 불러다 쓸 수 있도록 export
export default useAuthStore;
