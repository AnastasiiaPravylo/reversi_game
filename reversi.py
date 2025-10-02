import pygame
import sys
import copy

pygame.init()

BOARD_SIZE = 8
CELL_SIZE = 70
FRAME_WIDTH = 15
BOARD_HEIGHT = BOARD_SIZE * CELL_SIZE + FRAME_WIDTH * 2
BOARD_WIDTH = BOARD_SIZE * CELL_SIZE + FRAME_WIDTH * 2
INFO_PANEL_HEIGHT = 200
WINDOW_HEIGHT = BOARD_HEIGHT + INFO_PANEL_HEIGHT
WINDOW_WIDTH = BOARD_WIDTH


DARK_GREEN = (0, 100, 0)
FOREST_GREEN = (34, 139, 34)
BROWN = (101, 67, 33)
DARK_BROWN = (70, 40, 20)
BLACK = (20, 20, 20)
WHITE = (255, 255, 255)
LIGHT_GRAY = (220, 220, 220)
ORANGE = (255, 140, 0)
CORAL = (255, 87, 87)
DARK_GRAY = (60, 60, 60)


EMPTY = 0
PLAYER = 1
BOT = 2

class ReversiGame:
    def __init__(self):

        self.board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.curr_player = PLAYER
        self.is_over = False
        self.winner = None
        self.last_move = None
        self.anim_timer = 0
        
        self.board[3][3] = BOT
        self.board[3][4] = PLAYER
        self.board[4][3] = PLAYER
        self.board[4][4] = BOT
        
        self.screen = pygame.display.set_mode((WINDOW_WIDTH,WINDOW_HEIGHT))

        pygame.display.set_caption("Реверсі")

        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.Font(None, 52)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    #логіка гри
    def is_valid_move(self, row, col, plr):
        if self.board[row][col] != EMPTY:

            return False
        
        directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
        
        for dr, dc in directions:
            r, c = row + dr, col + dc
            caps = []
            
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                if self.board[r][c] == EMPTY:
                    break
                elif self.board[r][c] == plr:
                    if caps:
                        return True
                    break
                else:
                    caps.append((r, c))
                    r += dr
                    c += dc

        return False
    
    def make_move(self, row, col, plr):
        if not self.is_valid_move(row, col, plr):

            return False
        
        self.last_move = (row, col, plr)
        self.anim_timer = 90
        
        self.board[row][col] = plr

        directions = [(-1, -1),(-1, 0), (-1, 1), (0, -1), (0, 1),(1, -1), (1, 0), (1, 1)]
        
        for dr, dc in directions:
            r, c = row + dr, col + dc
            caps = []
            
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                if self.board[r][c] == EMPTY:
                    break
                elif self.board[r][c] == plr:
                    for cap_r, cap_c in caps:
                        self.board[cap_r][cap_c] = plr
                    break
                else:
                    caps.append((r, c))
                    r += dr
                    c += dc
        
        return True
    
    def get_valid_moves(self, plr):
        mvs = []
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if self.is_valid_move(row, col, plr):
                    mvs.append((row, col))
        return mvs
    
    #алгоритм minimax
    def evaluate_board(self):
        player_count = sum(row.count(PLAYER) for row in self.board)
        bot_count = sum(row.count(BOT) for row in self.board)
        
        corners = [(0, 0),(0, 7), (7, 0), (7, 7)]
        corner_scr = 0
        for r, c in corners:
            if self.board[r][c] == BOT:
                corner_scr += 25
            elif self.board[r][c] == PLAYER:
                corner_scr -= 25
        
        bot_mvs = len(self.get_valid_moves(BOT))
        plr_mvs = len(self.get_valid_moves(PLAYER))
        mobility = bot_mvs - plr_mvs
        
        return (bot_count - player_count) + corner_scr + mobility*2
    
    def minimax(self, board, depth, alpha, beta, max_plr):
        if depth == 0:
            return self.evaluate_board()
        
        if max_plr:
            max_ev = float('-inf')
            mvs = self.get_valid_moves(BOT)
            if not mvs:
                return self.evaluate_board()
            
            for row, col in mvs:
                temp_board = copy.deepcopy(self.board)
                self.make_move(row, col, BOT)
                
                eval_score = self.minimax(self.board, depth - 1, alpha, beta, False)
                self.board = temp_board
                
                max_ev = max(max_ev, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break

            return max_ev
        else:
            min_ev = float('inf')
            mvs = self.get_valid_moves(PLAYER)
            if not mvs:
                return self.evaluate_board()
            
            for row, col in mvs:
                temp_board = copy.deepcopy(self.board)
                self.make_move(row, col, PLAYER)
                
                eval_score = self.minimax(self.board, depth - 1, alpha, beta, True)
                self.board = temp_board
                
                min_ev = min(min_ev, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break

            return min_ev
    
    def get_bot_move(self):
        best_mv = None
        best_scr = float('-inf')
        
        mvs = self.get_valid_moves(BOT)
        if not mvs:

            return None
        
        for row, col in mvs:
            temp_board = copy.deepcopy(self.board)
            self.make_move(row, col, BOT)
            
            scr = self.minimax(self.board, 4, float('-inf'), float('inf'), False)
            self.board = temp_board
            
            if scr > best_scr:
                best_scr = scr
                best_mv = (row, col)
        
        return best_mv
    
    def check_game_over(self):

        player_moves = self.get_valid_moves(PLAYER)
        bot_moves = self.get_valid_moves(BOT)
        
        if not player_moves and not bot_moves:
            self.is_over = True
            player_count = sum(row.count(PLAYER) for row in self.board)
            bot_count = sum(row.count(BOT) for row in self.board)
            
            if player_count > bot_count:
                self.winner = PLAYER
            elif bot_count > player_count:
                self.winner = BOT
            else:
                self.winner = None
    
    #інтерфейс гри
    def draw_board(self):

        pygame.draw.rect(self.screen, DARK_BROWN, (0, 0, BOARD_WIDTH, BOARD_HEIGHT))
        
        inner_x = FRAME_WIDTH
        inner_y = FRAME_WIDTH
        inner_width = BOARD_SIZE * CELL_SIZE
        inner_height = BOARD_SIZE * CELL_SIZE

        pygame.draw.rect(self.screen, BROWN, (inner_x, inner_y, inner_width, inner_height))
        
        board_offset = FRAME_WIDTH

        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x = col * CELL_SIZE + board_offset
                y = row * CELL_SIZE + board_offset
                
                pygame.draw.rect(self.screen, DARK_GREEN, (x, y, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(self.screen, BLACK, (x, y, CELL_SIZE, CELL_SIZE), 1)
                
                if self.board[row][col] == PLAYER:
                    center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
                    rad = CELL_SIZE // 2 - 8
                    pygame.draw.circle(self.screen, BLACK, center, rad)
                elif self.board[row][col] == BOT:
                    center = (x + CELL_SIZE // 2, y + CELL_SIZE // 2)
                    rad = CELL_SIZE // 2 - 8
                    pygame.draw.circle(self.screen, WHITE, center, rad)
        
        if self.last_move and self.anim_timer > 0:
            move_row, move_col, move_player = self.last_move
            if move_player == BOT:
                x = move_col * CELL_SIZE + board_offset
                y = move_row * CELL_SIZE + board_offset
                if self.anim_timer % 20 < 10:
                    pygame.draw.rect(self.screen, ORANGE, (x, y, CELL_SIZE, CELL_SIZE), 4)
        
        if self.curr_player == PLAYER and not self.is_over:
            valid_mvs = self.get_valid_moves(PLAYER)
            for row, col in valid_mvs:
                x = col * CELL_SIZE + CELL_SIZE // 2 + board_offset
                y = row * CELL_SIZE + CELL_SIZE // 2 + board_offset
                pygame.draw.circle(self.screen, ORANGE, (x, y), 10)
                pygame.draw.circle(self.screen, DARK_GREEN, (x, y), 6)
    
    def draw_info_panel(self):
        panel_y = BOARD_HEIGHT
        pygame.draw.rect(self.screen, LIGHT_GRAY, (0, panel_y, WINDOW_WIDTH, INFO_PANEL_HEIGHT))
        
        player_count = sum(row.count(PLAYER) for row in self.board)
        bot_count = sum(row.count(BOT) for row in self.board)
        
        left_margin = 40
        right_margin = 40
        gap = 30
        
        card_height = 70
        card_width = 220
        
        #рахунок гравця
        player_card_x = left_margin
        player_card_y = panel_y + 20
        
        pygame.draw.rect(self.screen, WHITE, (player_card_x, player_card_y, card_width, card_height), border_radius=8)
        pygame.draw.rect(self.screen, DARK_GRAY, (player_card_x, player_card_y, card_width, card_height), 2, border_radius=8)
        
        player_label = self.small_font.render("Ви (чорні)", True, BLACK)
        self.screen.blit(player_label, (player_card_x + 15, player_card_y + 12))
        player_score = self.font.render(str(player_count), True, BLACK)
        self.screen.blit(player_score, (player_card_x + 15, player_card_y + 35))
        
        # рахунок бота
        bot_card_x = left_margin
        bot_card_y = panel_y + 105
        
        pygame.draw.rect(self.screen, WHITE, (bot_card_x, bot_card_y, card_width, card_height), border_radius=8)
        pygame.draw.rect(self.screen, DARK_GRAY, (bot_card_x, bot_card_y, card_width, card_height), 2, border_radius=8)
        
        bot_label = self.small_font.render("Бот (білі)", True, BLACK)
        self.screen.blit(bot_label, (bot_card_x + 15, bot_card_y + 12))
        bot_score = self.font.render(str(bot_count), True, BLACK)
        self.screen.blit(bot_score, (bot_card_x + 15, bot_card_y + 35))
        
        right_section_x = player_card_x + card_width + gap
        
        # статус гри
        if not self.is_over:
            status_text = "Ваш хід" if self.curr_player == PLAYER else "Хід бота"
            status_color = DARK_GREEN if self.curr_player == PLAYER else CORAL
        else:

            if self.winner == PLAYER:
                status_text = "ПЕРЕМОГА!"
                status_color = ORANGE

            elif self.winner == BOT:
                status_text = "ПОРАЗКА"
                status_color = CORAL

            else:
                status_text = "НІЧИЯ"
                status_color = DARK_GRAY
        
        status_width = 280
        status_height = 50

        status_bg = pygame.Rect(right_section_x, panel_y + 20, status_width, status_height)
        pygame.draw.rect(self.screen, status_color, status_bg, border_radius=8)
        status_surface = self.font.render(status_text, True, WHITE)
        status_rect = status_surface.get_rect(center=status_bg.center)
        self.screen.blit(status_surface, status_rect)
        
        controls_y = panel_y + 85
        controls = [
            "R - нова гра",
            "ESC - вихід з гри"
        ]
        
        for i, txt in enumerate(controls):
            rendered = self.small_font.render(txt, True, DARK_GRAY)
            self.screen.blit(rendered, (right_section_x, controls_y + i * 30))
    
    def handle_click(self, pos):
        if self.is_over or self.curr_player != PLAYER:
            return
        
        x, y = pos
        if y >= BOARD_HEIGHT:
            return
        
        col = (x - FRAME_WIDTH) // CELL_SIZE
        row = (y - FRAME_WIDTH) // CELL_SIZE
        
        if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:

            if self.make_move(row, col, PLAYER):
                self.curr_player = BOT
                self.check_game_over()
    
    def bot_turn(self):
        if self.is_over or self.curr_player != BOT:
            return
        
        best_mv = self.get_bot_move()
        if best_mv:
            row, col = best_mv
            self.make_move(row, col, BOT)
        
        self.curr_player = PLAYER
        self.check_game_over()
        
        if not self.get_valid_moves(PLAYER) and not self.is_over:
            self.curr_player = BOT
    
    def reset_game(self):
        self.__init__()
    
    #ігровий цикл
    def run(self):
        running = True
        bot_delay = 0
        
        while running:
            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        running = False
                        
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
            
            if self.anim_timer > 0:
                self.anim_timer -= 1
            
            if self.curr_player == BOT and not self.is_over and self.anim_timer == 0:
                bot_delay += 1
                if bot_delay > 60:
                    self.bot_turn()
                    bot_delay = 0
            
            self.screen.fill(BLACK)
            self.draw_board()
            self.draw_info_panel()
            
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = ReversiGame()
    game.run()