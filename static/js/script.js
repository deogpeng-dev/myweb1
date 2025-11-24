// 방명록 목록 불러오기 & 화면에 표시
async function loadGuestbook() {
    const res = await fetch("/api/guestbook");
    const data = await res.json();
    const guestList = document.getElementById("guestList");
    guestList.innerHTML = "";
    if (data.length === 0) {
        guestList.innerHTML = "<p>방명록이 없습니다.</p>";
        return;
    }
    data.forEach(entry => {
        const div = document.createElement("div");
        div.className = "guest-card";
        div.innerHTML = `
            <p class="author">${entry.author}</p>
            <p class="content">${entry.content}</p>
        `;
        guestList.appendChild(div);
    });
}

// 페이지 로드 시 방명록 자동 불러오기
window.onload = loadGuestbook;
