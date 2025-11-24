document.getElementById("loginForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = e.target.username.value.trim();
    const password = e.target.password.value.trim();

    if (!username || !password) {
        alert("아이디와 비밀번호를 입력하세요.");
        return;
    }

    try {
        const response = await fetch("/login", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ username, password }),
        });

        if (!response.ok) {
            const data = await response.json();
            alert(data.detail || "로그인 실패");
            return;
        }
        
        const data = await response.json();
        // 로그인 성공 시 사용자 이름을 저장 (선택 사항이지만 유용)
        localStorage.setItem("username", data.username); 

        alert("로그인 성공!");
        window.location.href = "/guestbook";
    } catch (err) {
        alert("오류가 발생했습니다.");
        console.error(err);
    }
});