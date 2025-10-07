import { useEffect, useState } from "react";
import { fetchGuestbooks, addGuestbook, updateGuestbook, deleteGuestbook } from "./GuestbooksLogic";
import useAuthStore from "../../store/auth";
import "./Guestbooks.css";

export default function Guestbooks() {
  const [guestbooks, setGuestbooks] = useState([]);
  const [content, setContent] = useState("");
  const { logout } = useAuthStore();

  useEffect(() => {
    fetchGuestbooks(setGuestbooks);
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    await addGuestbook(content, setContent, setGuestbooks);
  };

  return (
    <div className="guestbook-container">
      <h2>방명록</h2>
      <button onClick={logout}>로그아웃</button>

      <form onSubmit={handleSubmit}>
        <input
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="내용을 입력하세요"
        />
        <button type="submit">등록</button>
      </form>

      <ul>
        {guestbooks.map((g) => (
          <li key={g.id}>
            {g.content}
            <button onClick={() => deleteGuestbook(g.id, setGuestbooks)}>삭제</button>
            <button
              onClick={() => {
                const newContent = prompt("수정할 내용:", g.content);
                if (newContent) updateGuestbook(g.id, newContent, setGuestbooks);
              }}
            >
              수정
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
