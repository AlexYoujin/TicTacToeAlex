import random

PLAYER_EMOJI = "❌"
COMPUTER_EMOJI = "⭕"
EMPTY_EMOJI = "⬜️"
BLOCK_SIZE = 3  # каждая логическая клетка 3x3 эмодзи

ROW_LABELS = ["1", "2", "3"]
COL_LABELS = ["A", "B", "C"]

class GameManager:
    def __init__(self):
        self.games = {}

    def start_game(self, user_id):
        self.games[user_id] = [['.']*3 for _ in range(3)]

    def has_game(self, user_id):
        return user_id in self.games

    def render_board(self, user_id):
        board = self.games[user_id]
        lines = []

        for row in board:
            # Для каждой логической строки создаем BLOCK_SIZE физических строк
            for _ in range(BLOCK_SIZE):
                line = ""
                for cell in row:
                    symbol = PLAYER_EMOJI if cell == 'X' else COMPUTER_EMOJI if cell == 'O' else EMPTY_EMOJI
                    line += symbol * BLOCK_SIZE + " "
                lines.append(line.rstrip())
            lines.append("")  # пустая строка между логическими строками

        return "\n".join(lines).strip()  # убираем лишние пробелы сверху/снизу

    def process_move(self, user_id, move):
        board = self.games[user_id]
        mapping = {'A': 0, 'B': 1, 'C': 2}

        try:
            row = int(move[1]) - 1
            col = mapping[move[0].upper()]
            if board[row][col] != '.':
                return "Эта клетка занята, выберите другую."
        except (IndexError, KeyError, ValueError):
            return "Некорректный ход. Используйте формат A1, B2, C3."

        board[row][col] = 'X'

        winner = self.check_winner(board)
        if winner:
            text = self.render_board(user_id)
            if winner == 'player':
                promo = str(random.randint(10000, 99999))
                del self.games[user_id]
                return f"{text}\nВы выиграли! Промокод: {promo}"
            elif winner == 'computer':
                del self.games[user_id]
                return f"{text}\nКомпьютер выиграл!"
            else:
                del self.games[user_id]
                return f"{text}\nНичья!"

        self.computer_move(board)

        winner = self.check_winner(board)
        text = self.render_board(user_id)
        if winner:
            if winner == 'player':
                promo = str(random.randint(10000, 99999))
                del self.games[user_id]
                return f"{text}\nВы выиграли! Промокод: {promo}"
            elif winner == 'computer':
                del self.games[user_id]
                return f"{text}\nКомпьютер выиграл!"
            else:
                del self.games[user_id]
                return f"{text}\nНичья!"
        else:
            return text

    def computer_move(self, board):
        free_cells = [(r, c) for r in range(3) for c in range(3) if board[r][c] == '.']
        if free_cells:
            r, c = random.choice(free_cells)
            board[r][c] = 'O'

    def check_winner(self, board):
        lines = board + list(zip(*board))
        lines.append([board[i][i] for i in range(3)])
        lines.append([board[i][2-i] for i in range(3)])

        for line in lines:
            if all(cell == 'X' for cell in line):
                return 'player'
            if all(cell == 'O' for cell in line):
                return 'computer'

        if all(cell != '.' for row in board for cell in row):
            return 'draw'

        return None
