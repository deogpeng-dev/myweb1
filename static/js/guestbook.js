// guestbook.js

// 방명록 목록 불러오기 & 화면에 표시
async function loadGuestbook() {
    // 🟢 핵심 수정: API 경로를 /api/guestbook 으로 변경
    const res = await fetch("/api/guestbook"); 
    
    if (!res.ok) {
        // 실제로는 오류 메시지를 받아오는 것이 좋지만, 임시로
        console.error("방명록 목록 불러오기 실패"); 
        return;
    }
    
    const entries = await res.json();
    const guestList = document.getElementById("guestList");
    guestList.innerHTML = "";
    
    if (entries.length === 0) {
        guestList.innerHTML = "<p style='text-align: center; color: #7f8c8d; padding: 20px;'>작성된 방명록이 없습니다. 첫 글을 작성해 보세요!</p>";
        return;
    }
    
    entries.forEach(entry => {
        const div = document.createElement("div");
        div.classList.add("guest-card");
        div.innerHTML = `<div class="author">작성자: ${entry.author}</div><div class="content">${entry.content}</div>`;
        guestList.appendChild(div);
    });
}

document.getElementById("guestbookForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    // guestbook.html에 id="author" input이 있으므로, 해당 값을 사용합니다.
    const author = e.target.author.value.trim();
    const content = e.target.content.value.trim();

    if (!author || !content) {
        alert("작성자와 내용을 입력하세요.");
        return;
    }
    
    try {
        // POST 요청은 /guestbook 경로를 그대로 사용
        const response = await fetch("/guestbook", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ author, content }), 
        });

        if (!response.ok) {
            const data = await response.json();
            alert(data.detail || "글 작성 실패");
            return;
        }
        
        alert("글 작성 완료!");
        e.target.reset(); // 폼 초기화
        loadGuestbook(); // 방명록 목록 새로고침
    } catch (err) {
        alert("오류가 발생했습니다.");
        console.error(err);
    }
});

// 페이지 로드 시 방명록 자동 불러오기
window.onload = loadGuestbook;