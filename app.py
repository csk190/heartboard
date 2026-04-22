import streamlit as st
import streamlit.components.v1 as components

# 페이지 설정
st.set_page_config(
    page_title="마음 여행 브루마블",
    page_icon="🎲",
    layout="centered"
)

# HTML/JS 코드 (보내주신 코드를 문자열로 담았습니다)
html_code = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>마음 여행 브루마블</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&display=swap');
        body {
            font-family: 'Noto Sans KR', sans-serif;
            touch-action: manipulation;
            background-color: #f9fafb;
        }
        .board {
            display: grid;
            grid-template-columns: repeat(8, 1fr);
            grid-template-rows: repeat(5, 1fr);
            gap: 8px;
            width: 95vw;
            height: 65vw;
            max-width: 800px;
            max-height: 500px;
            position: relative;
            margin: 0 auto;
        }
        .space {
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            font-size: 0.9rem;
            position: relative;
            text-align: center;
            padding: 4px;
            background-color: white;
        }
        .my-story-space {
            background-color: #e9d5ff !important;
            border-color: #c084fc;
            color: #581c87;
        }
        .player-token {
            width: 24px;
            height: 24px;
            border-radius: 50%;
            position: absolute;
            transition: all 0.5s ease-in-out;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 0.8rem;
            font-weight: bold;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
            border: 2px solid white;
            z-index: 5;
        }
        .modal-backdrop {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0, 0, 0, 0.6);
            display: flex;
            align-items: center;
            justify-content: center;
            z-index: 100;
        }
        .modal-content {
            background-color: white;
            padding: 2rem;
            border-radius: 16px;
            width: 90%;
            max-width: 500px;
            text-align: center;
            box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        }
        .start-screen { display: flex; }
        .game-screen { display: none; }
    </style>
</head>
<body class="p-2">

    <div id="startScreen" class="modal-backdrop start-screen">
        <div class="modal-content">
            <h1 class="text-3xl font-bold text-gray-800 mb-4">마음 여행 브루마블</h1>
            <p class="text-gray-600 mb-6">함께 플레이할 인원 수를 선택해주세요.</p>
            <div class="flex justify-center gap-4">
                <button onclick="startGame(2)" class="px-6 py-3 bg-blue-500 text-white rounded-lg font-bold shadow-md">2명</button>
                <button onclick="startGame(3)" class="px-6 py-3 bg-green-500 text-white rounded-lg font-bold shadow-md">3명</button>
                <button onclick="startGame(4)" class="px-6 py-3 bg-yellow-500 text-white rounded-lg font-bold shadow-md">4명</button>
            </div>
        </div>
    </div>
    
    <div id="gameScreen" class="game-screen flex-col items-center">
        <div class="board mb-6" id="board"></div>

        <div class="flex items-center justify-center gap-6 w-full">
            <div class="text-center">
                <p class="text-sm font-semibold">현재 차례</p>
                <div id="currentPlayerIndicator" class="w-12 h-12 rounded-full mx-auto mt-1 shadow-inner"></div>
            </div>
            
            <button id="rollDiceBtn" class="bg-indigo-600 text-white font-bold text-lg px-8 py-4 rounded-xl shadow-lg">
                주사위 굴리기
            </button>

            <div class="text-center">
                <p class="text-sm font-semibold">주사위</p>
                <div id="diceResult" class="w-12 h-12 bg-white rounded-lg flex items-center justify-center text-2xl font-bold text-indigo-600 mt-1 shadow-md">?</div>
            </div>
        </div>
    </div>

    <div id="situationModal" class="modal-backdrop hidden">
        <div class="modal-content">
            <h2 id="modalTitle" class="text-2xl font-bold text-indigo-600 mb-4">상황 카드</h2>
            <p id="situationText" class="text-lg text-gray-700 mb-6"></p>
            <p id="modalPrompt" class="text-xl font-bold text-gray-800 mb-6"></p>
            <button id="closeModalBtn" class="w-full bg-indigo-500 text-white font-bold py-3 rounded-lg">다음 차례로</button>
        </div>
    </div>

    <script>
        const boardElement = document.getElementById('board');
        const rollDiceBtn = document.getElementById('rollDiceBtn');
        const diceResultElement = document.getElementById('diceResult');
        const currentPlayerIndicator = document.getElementById('currentPlayerIndicator');
        const situationModal = document.getElementById('situationModal');
        const modalTitle = document.getElementById('modalTitle');
        const situationText = document.getElementById('situationText');
        const modalPrompt = document.getElementById('modalPrompt');
        const closeModalBtn = document.getElementById('closeModalBtn');
        const startScreen = document.getElementById('startScreen');
        const gameScreen = document.getElementById('gameScreen');

        const boardSpaces = 22;
        const myStorySpaces = [4, 9, 14, 20];
        const playerColors = ['bg-red-500', 'bg-blue-500', 'bg-green-500', 'bg-yellow-500'];
        const situationCards = [
            "열정적으로 준비한 수업에 학생들이 집중해주었다.",
            "학부모님께 감사 인사를 들었다.",
            "학생이 나의 조언으로 문제를 해결했다.",
            "교실에서 예상치 못한 갈등이 발생했다.",
            "중요한 공문 마감일을 전날 알게 되었다.",
            "동료 교사가 간식을 챙겨주었다.",
            "수업 중 무기력한 학생이 있어 마음이 쓰였다.",
            "퇴근 직전 긴급 업무가 생겼다.",
            "학생이 오늘 수업 재미있었다고 말했다.",
            "공개수업을 성공적으로 마쳤다.",
            "우리 반 학생들이 칭찬을 받았다.",
            "공들인 행사가 갑자기 취소되었다.",
            "방학 전 학생의 감사 편지를 받았다.",
            "회의가 너무 길어져 지쳤다.",
            "새로운 교육 정책에 적응해야 한다."
        ];

        let players = [];
        let currentPlayerIndex = 0;
        let gameActive = false;
        let boardPath = [];

        function createBoardPath() {
            const path = [];
            for (let i = 0; i < 8; i++) path.push({ row: 1, col: i + 1 });
            for (let i = 1; i < 4; i++) path.push({ row: i + 1, col: 8 });
            for (let i = 7; i > 0; i--) path.push({ row: 5, col: i });
            for (let i = 4; i > 1; i--) path.push({ row: i, col: 1 });
            boardPath = path;
        }

        function createBoard() {
            boardPath.forEach((p, index) => {
                const space = document.createElement('div');
                space.className = 'space';
                space.style.gridRow = p.row;
                space.style.gridColumn = p.col;
                space.dataset.spaceIndex = index;

                if (index === 0) { space.style.backgroundColor = '#a7f3d0'; space.textContent = '시작'; }
                else if (index === boardSpaces - 1) { space.style.backgroundColor = '#fecaca'; space.textContent = '도착'; }
                else if (myStorySpaces.includes(index)) { space.classList.add('my-story-space'); space.textContent = '나의 이야기'; }
                
                boardElement.appendChild(space);
            });
        }

        function startGame(playerCount) {
            players = [];
            for (let i = 0; i < playerCount; i++) {
                players.push({ id: i + 1, position: 0, color: playerColors[i] });
                const token = document.createElement('div');
                token.id = `player-${i+1}`;
                token.className = `player-token ${playerColors[i]}`;
                token.textContent = i + 1;
                boardElement.appendChild(token);
            }
            gameActive = true;
            updatePlayerTokens();
            updateCurrentPlayerIndicator();
            startScreen.style.display = 'none';
            gameScreen.style.display = 'flex';
        }

        function updatePlayerTokens() {
            players.forEach(player => {
                const token = document.getElementById(`player-${player.id}`);
                const targetSpace = document.querySelector(`[data-space-index='${player.position}']`);
                if (targetSpace) {
                    const offset = (player.id - 1) * 6 - 8;
                    token.style.left = `${targetSpace.offsetLeft + targetSpace.offsetWidth / 2 - 12 + offset}px`;
                    token.style.top = `${targetSpace.offsetTop + targetSpace.offsetHeight / 2 - 12}px`;
                }
            });
        }

        function updateCurrentPlayerIndicator() {
            currentPlayerIndicator.className = `w-12 h-12 rounded-full mx-auto mt-1 shadow-inner ${players[currentPlayerIndex].color}`;
        }

        rollDiceBtn.addEventListener('click', () => {
            if (!gameActive) return;
            const diceValue = Math.floor(Math.random() * 6) + 1;
            diceResultElement.textContent = diceValue;
            rollDiceBtn.disabled = true;
            movePlayer(diceValue);
        });

        function movePlayer(steps) {
            let player = players[currentPlayerIndex];
            let targetPos = (player.position + steps);
            if (targetPos >= boardSpaces) targetPos = boardSpaces - 1;

            let moveInterval = setInterval(() => {
                player.position++;
                updatePlayerTokens();
                if (player.position >= targetPos) {
                    clearInterval(moveInterval);
                    setTimeout(() => {
                        if (player.position === boardSpaces - 1) showEndGameMessage();
                        else if (myStorySpaces.includes(player.position)) showMyStoryModal();
                        else showSituationCard();
                    }, 500);
                }
            }, 300);
        }

        function showModal(title, text, prompt) {
            modalTitle.textContent = title;
            situationText.textContent = text;
            modalPrompt.textContent = prompt;
            situationModal.classList.remove('hidden');
        }

        function showSituationCard() {
            const randomIndex = Math.floor(Math.random() * situationCards.length);
            showModal('상황 카드', situationCards[randomIndex], '"이럴 때 어떤 마음이 들까요?"');
        }

        function showMyStoryModal() {
            showModal('나의 이야기', '최근 학교 생활에서 겪었던 경험을 자유롭게 이야기해주세요.', '동료 교사들과 마음을 나눠보세요.');
        }

        closeModalBtn.addEventListener('click', () => {
            situationModal.classList.add('hidden');
            if (gameActive) {
                currentPlayerIndex = (currentPlayerIndex + 1) % players.length;
                updateCurrentPlayerIndicator();
                rollDiceBtn.disabled = false;
            }
        });

        function showEndGameMessage() {
            gameActive = false;
            showModal('게임 종료!', `플레이어 ${players[currentPlayerIndex].id} 도착!`, '수고하셨습니다!');
            closeModalBtn.textContent = "다시 시작";
            closeModalBtn.onclick = () => location.reload();
        }

        createBoardPath();
        createBoard();
        window.addEventListener('resize', updatePlayerTokens);
    </script>
</body>
</html>
"""

# Streamlit 앱 화면에 HTML 출력
components.html(html_code, height=800, scrolling=True)
