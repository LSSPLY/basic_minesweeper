import random
from enum import Enum
from tkinter import *

from PIL import Image, ImageTk

ROWS = 15  # default 15
COLS = 25  # default 25

MINES_PERCENTAGE = 20

CELL_SIZE = 28

IS_GAME_OVER = False


class CellState(Enum):
    HIDDEN = 1
    REVEALED_SAFE = 2
    REVEALED_MINE = 3
    FLAGGED = 4


class Cell:
    def __init__(self):
        self.is_mine = (
            True if random.randrange(int(100 / MINES_PERCENTAGE) + 1) == 0 else False
        )
        self.state = CellState.HIDDEN
        self.neighbor_mines = 0


neighbour_r = [-1, -1, -1, 0, 0, 1, 1, 1]
neighbour_c = [-1, 0, 1, -1, 1, -1, 0, 1]

mines_cnt = 0
flags_cnt = 0
unreveled_cells = ROWS * COLS

grid = []
for r in range(ROWS):
    grid.append([])
    for c in range(COLS):
        grid[r].append(Cell())


def initialize_game():
    global mines_cnt, flags_cnt, unreveled_cells, IS_GAME_OVER
    mines_cnt = 0
    flags_cnt = 0
    unreveled_cells = ROWS * COLS
    IS_GAME_OVER = False
    for r in range(ROWS):
        for c in range(COLS):
            grid[r][c].is_mine = (
                True
                if random.randrange(int(100 / MINES_PERCENTAGE) + 1) == 0
                else False
            )
    for r in range(ROWS):
        for c in range(COLS):
            if grid[r][c].is_mine == True:
                mines_cnt += 1
                continue
            grid[r][c].neighbor_mines = 0
            for i in range(8):
                rr = r + neighbour_r[i]
                cc = c + neighbour_c[i]
                if rr < 0 or rr >= ROWS or cc < 0 or cc >= COLS:
                    continue
                if grid[rr][cc].is_mine == True:
                    grid[r][c].neighbor_mines += 1


initialize_game()


# def DisplayGrid():
#     for r in range(ROWS):
#         for c in range(COLS):
#             print(1 if grid[r][c].is_mine == True else 0, end=" ")
#         print()
#
#
# DisplayGrid()


def on_cell_left_click(r, c):
    global IS_GAME_OVER
    if IS_GAME_OVER:
        return
    global unreveled_cells
    print(f"Left Clicked on cell ({r}, {c})")
    if grid[r][c].state == CellState.FLAGGED:
        grid[r][c].state = CellState.HIDDEN
        tk_grid[r][c].config(image=hidden_img)
    elif grid[r][c].state == CellState.HIDDEN:
        if grid[r][c].is_mine == True:
            IS_GAME_OVER = True
            header_face.config(image=lose_face_img)
            grid[r][c].state = CellState.REVEALED_MINE
            tk_grid[r][c].config(image=clicked_mine_img)
            for rr in range(ROWS):
                for cc in range(COLS):
                    if (
                        grid[rr][cc].is_mine == True
                        and grid[rr][cc].state == CellState.HIDDEN
                    ):

                        grid[rr][cc].state = CellState.REVEALED_MINE
                        tk_grid[rr][cc].config(image=revealed_mine_img)
                    elif (
                        grid[rr][cc].is_mine == False
                        and grid[rr][cc].state == CellState.FLAGGED
                    ):
                        grid[rr][cc].state = CellState.REVEALED_SAFE
                        tk_grid[rr][cc].config(image=revealed_flagged_mine_img)
            print("Game Over")
        else:
            grid[r][c].state = CellState.REVEALED_SAFE
            if grid[r][c].neighbor_mines == 0:
                tk_grid[r][c].config(image=revealed_0_neighbours_img)
                # flood fill
                grid_queue = [(r, c)]
                while len(grid_queue) > 0:
                    cell = grid_queue.pop(0)
                    unreveled_cells -= 1
                    for i in range(8):
                        rr = cell[0] + neighbour_r[i]
                        cc = cell[1] + neighbour_c[i]
                        if rr < 0 or rr >= ROWS or cc < 0 or cc >= COLS:
                            continue
                        if (
                            grid[rr][cc].state == CellState.HIDDEN
                            and grid[rr][cc].is_mine == False
                        ):
                            grid[rr][cc].state = CellState.REVEALED_SAFE
                            if grid[rr][cc].neighbor_mines == 0:
                                tk_grid[rr][cc].config(image=revealed_0_neighbours_img)
                                grid_queue.append((rr, cc))
                            else:
                                unreveled_cells -= 1
                                update_revealed_cell_with_neighbours(
                                    rr, cc, grid[rr][cc].neighbor_mines
                                )

            else:
                unreveled_cells -= 1
                update_revealed_cell_with_neighbours(r, c, grid[r][c].neighbor_mines)
            print(unreveled_cells, mines_cnt)
            if unreveled_cells == mines_cnt:
                IS_GAME_OVER = True
                header_face.config(image=win_face_img)
                print("You Win")


def on_cell_right_click(r, c):
    global IS_GAME_OVER
    if IS_GAME_OVER:
        return
    global flags_cnt
    print(f"Right Clicked on cell ({r}, {c})")
    if grid[r][c].state == CellState.HIDDEN:
        flags_cnt += 1
        grid[r][c].state = CellState.FLAGGED
        tk_grid[r][c].config(image=flagged_img)
    elif grid[r][c].state == CellState.FLAGGED:
        flags_cnt -= 1
        grid[r][c].state = CellState.HIDDEN
        tk_grid[r][c].config(image=hidden_img)
    update_score()


def update_revealed_cell_with_neighbours(r, c, cnt):
    if cnt == 1:
        tk_grid[r][c].config(image=revealed_1_neighbour_img)
    elif cnt == 2:
        tk_grid[r][c].config(image=revealed_2_neighbours_img)
    elif cnt == 3:
        tk_grid[r][c].config(image=revealed_3_neighbours_img)
    elif cnt == 4:
        tk_grid[r][c].config(image=revealed_4_neighbours_img)
    elif cnt == 5:
        tk_grid[r][c].config(image=revealed_5_neighbours_img)
    elif cnt == 6:
        tk_grid[r][c].config(image=revealed_6_neighbours_img)
    elif cnt == 7:
        tk_grid[r][c].config(image=revealed_7_neighbours_img)
    elif cnt == 8:
        tk_grid[r][c].config(image=revealed_8_neighbours_img)


def update_score():
    score = mines_cnt - flags_cnt
    print(score)
    pass


window = Tk()
hidden_img = ImageTk.PhotoImage(
    Image.open("icons/HiddenCell.png").resize((CELL_SIZE, CELL_SIZE))
)
flagged_img = ImageTk.PhotoImage(
    Image.open("icons/FlaggedCell.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_0_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed0Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_1_neighbour_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed1Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_2_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed2Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_3_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed3Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_4_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed4Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_5_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed5Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_6_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed6Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_7_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed7Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_8_neighbours_img = ImageTk.PhotoImage(
    Image.open("icons/Revealed8Neighbours.png").resize((CELL_SIZE, CELL_SIZE))
)
clicked_mine_img = ImageTk.PhotoImage(
    Image.open("icons/ClickedMine.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_mine_img = ImageTk.PhotoImage(
    Image.open("icons/RevealedMine.png").resize((CELL_SIZE, CELL_SIZE))
)
revealed_flagged_mine_img = ImageTk.PhotoImage(
    Image.open("icons/RevealedFlaggedMine.png").resize((CELL_SIZE, CELL_SIZE))
)
idle_face_img = ImageTk.PhotoImage(
    Image.open("icons/IdleFace.png").resize((CELL_SIZE * 2, CELL_SIZE * 2))
)
win_face_img = ImageTk.PhotoImage(
    Image.open("icons/WinFace.png").resize((CELL_SIZE * 2, CELL_SIZE * 2))
)
lose_face_img = ImageTk.PhotoImage(
    Image.open("icons/LoseFace.png").resize((CELL_SIZE * 2, CELL_SIZE * 2))
)

window.title("Minesweeper")
window.geometry(f"{ COLS * CELL_SIZE }x{ ROWS * CELL_SIZE + CELL_SIZE * 2 + 20}")

header = Frame(
    window,
    bg="#D4D4D4",
    width=COLS * CELL_SIZE,
    height=CELL_SIZE * 2 + 20,
)
header.pack()
header.place(x=0, y=0)
header_face = Label(
    header, image=idle_face_img, bd=0, highlightthickness=0, relief=FLAT
)
header_face.pack()
header_face.place(x=(COLS * CELL_SIZE) // 2 - CELL_SIZE, y=10)
header_face.bind("<Button-1>", lambda e: reset_game())
board = Frame(
    window,
    bg="#C3C3C3",
    width=COLS * CELL_SIZE,
    height=ROWS * CELL_SIZE,
)
board.pack()
board.place(x=0, y=CELL_SIZE * 2 + 20)


def reset_game():
    initialize_game()
    header_face.config(image=idle_face_img)
    for r in range(ROWS):
        for c in range(COLS):
            grid[r][c].state = CellState.HIDDEN
            tk_grid[r][c].config(image=hidden_img)


tk_grid = []
for r in range(ROWS):
    tk_grid.append([])
    for c in range(COLS):
        btn = Label(
            board, text="", image=hidden_img, bd=0, highlightthickness=0, relief=FLAT
        )
        btn.pack()
        btn.place(x=c * CELL_SIZE, y=r * CELL_SIZE, width=CELL_SIZE, height=CELL_SIZE)

        # Bind left and right mouse clicks
        btn.bind("<Button-1>", lambda e, r=r, c=c: on_cell_left_click(r, c))
        btn.bind("<Button-3>", lambda e, r=r, c=c: on_cell_right_click(r, c))

        tk_grid[r].append(btn)


window.mainloop()
