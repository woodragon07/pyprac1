import axios from "axios"; 
// 👉 Axios 라이브러리 불러오기. 브라우저(React) ↔ 서버(FastAPI) HTTP 통신 담당.

// ✅ 환경변수에서 API 주소 불러오기
const api = axios.create({
  // 👉 모든 요청의 공통 앞부분(URL). Vite 전용 환경변수에서 읽음.
  //    예) .env에 VITE_API_BASE=https://pyprac-be.onrender.com
  baseURL: import.meta.env.VITE_API_BASE,

  // 👉 쿠키/세션 같은 자격정보를 요청에 자동 포함할지 여부.
  //    - 토큰을 헤더로만 보낸다면 필수는 아님.
  //    - 백엔드가 쿠키 기반 세션을 쓴다면 true가 필요 + CORS(allow_credentials=True)도 필요.
  withCredentials: true,
});

// ✅ 요청 인터셉터 — 매 요청 전에 실행됨 (헤더 세팅, 로그 등)
api.interceptors.request.use((config) => {
  // 👉 브라우저 localStorage에서 액세스 토큰을 꺼냄.
  //    - 로그인 시 저장해둔 'access_token'을 읽어 Authorization 헤더에 붙인다.
  const token = localStorage.getItem("access_token");

  // 👉 토큰이 있으면 Bearer 스킴으로 헤더 추가.
  //    - 서버(FastAPI)는 Authorization: Bearer <토큰> 형식으로 인증 처리.
  if (token) config.headers.Authorization = `Bearer ${token}`;

  // 👉 수정한 config를 반드시 반환해야 Axios가 요청을 계속 진행함.
  return config;
  // (에러 케이스는 두 번째 콜백으로 처리 가능: (error) => Promise.reject(error))
});

// ✅ 응답 인터셉터 — 서버 응답을 받은 직후 실행됨
api.interceptors.response.use(
  // 👉 성공 응답(2xx)은 그대로 통과시켜 호출부가 사용하게 함.
  (res) => res,

  // 👉 실패 응답(4xx/5xx) 처리: 여기서 공통 에러 처리, 토큰 만료 대응 등을 수행.
  async (err) => {
    // 👉 인증 실패(401)라면 토큰 만료/무효 가능성이 큼.
    if (err.response?.status === 401) {
      // ❗ UX 단순 예시: 알림 후 로그인 페이지로 이동
      alert("세션이 만료되었습니다. 다시 로그인해주세요.");

      // 👉 더 이상 쓸 수 없는 토큰/사용자 정보 정리
      localStorage.removeItem("access_token");

      // 👉 강제 이동: 라우팅 훅 없이도 즉시 /login 으로 이동
      //    (SPA 히스토리 보존이 필요하면 react-router의 navigate를 사용하는 게 더 자연스러움)
      window.location.href = "/login";
    }

    // 👉 에러를 호출부로 다시 던져서, 페이지별 개별 처리(토스트, 폼 에러 표시 등)도 가능하게 함.
    return Promise.reject(err);
  }
);

// 👉 설정이 끝난 Axios 인스턴스를 외부에서 재사용할 수 있도록 export
export default api;
