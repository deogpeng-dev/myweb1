document.getElementById("registerForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = e.target.username.value.trim();
    const password = e.target.password.value.trim();

    if (!username || !password) {
        alert("아이디와 비밀번호를 입력하세요.");
        return;
    }

    try {
        const response = await fetch("/register", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({ username, password }),
        });

        if (!response.ok) {
            const data = await response.json();
            alert(data.detail || "회원가입 실패");
            return;
        }
        alert("회원가입 성공! 로그인 페이지로 이동합니다.");
        window.location.href = "/login";
    } catch (err) {
        alert("오류가 발생했습니다.");
        console.error(err);
    }
});