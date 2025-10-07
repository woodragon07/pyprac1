import api from "../../api/http";

// ✅ 방명록 불러오기
export const fetchGuestbooks = async (setGuestbooks) => {
  const res = await api.get("/guestbooks");
  setGuestbooks(res.data);
};

// ✅ 작성
export const addGuestbook = async (content, setContent, setGuestbooks) => {
  await api.post("/guestbooks", { content });
  setContent("");
  fetchGuestbooks(setGuestbooks);
};

// ✅ 수정
export const updateGuestbook = async (id, newContent, setGuestbooks) => {
  await api.put(`/guestbooks/${id}`, { content: newContent });
  fetchGuestbooks(setGuestbooks);
};

// ✅ 삭제
export const deleteGuestbook = async (id, setGuestbooks) => {
  await api.delete(`/guestbooks/${id}`);
  fetchGuestbooks(setGuestbooks);
};
