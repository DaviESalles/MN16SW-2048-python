"""Interface gráfica (Tkinter) do jogo 2048.

Este módulo cria a janela do jogo, desenha o tabuleiro e trata o teclado.
As regras do jogo (movimentos, fusões e estado da partida) ficam em
``logic.py`` e as cores, fontes e teclas ficam em ``constants.py``.

Para jogar, execute::

    python3 puzzle.py
"""

from tkinter import Frame, Label, Button, CENTER, messagebox, simpledialog

import random

import logic

import constants as c


def gen(size):
    """Sorteia um índice válido (linha ou coluna) do tabuleiro."""
    return random.randint(0, size - 1)


class GameGrid(Frame):
    """Janela principal do jogo.

    Atributos:
        grid_len: número de linhas e colunas escolhido ao abrir o jogo.
        commands: dicionário que associa cada tecla de movimento à função
            correspondente de ``logic`` (up, down, left, right).
        grid_cells: matriz de Labels, uma por célula do tabuleiro.
        matrix: estado atual do tabuleiro (lista de listas de inteiros).
        history_matrixs: estados anteriores, usados pelo desfazer (tecla B).
        moves: quantidade de jogadas válidas da partida atual.
        moves_label: Label que exibe o contador de movimentos.
    """

    def __init__(self):
        """Monta a janela, cria o tabuleiro e inicia o laço de eventos."""
        Frame.__init__(self)

        self.grid()
        self.master.title('2048')
        self.grid_len = self.ask_grid_len()
        self.master.bind("<Key>", self.key_down)

        self.commands = {
            c.KEY_UP: logic.up,
            c.KEY_DOWN: logic.down,
            c.KEY_LEFT: logic.left,
            c.KEY_RIGHT: logic.right,
            c.KEY_UP_ALT1: logic.up,
            c.KEY_DOWN_ALT1: logic.down,
            c.KEY_LEFT_ALT1: logic.left,
            c.KEY_RIGHT_ALT1: logic.right,
            c.KEY_UP_ALT2: logic.up,
            c.KEY_DOWN_ALT2: logic.down,
            c.KEY_LEFT_ALT2: logic.left,
            c.KEY_RIGHT_ALT2: logic.right,
        }

        self.grid_cells = []
        # O contador precisa existir antes de init_grid, que cria o Label.
        self.moves = 0
        self.moves_label = None
        self.theme = "light"
        self.init_grid()
        self.restart_game()

        self.mainloop()

    def ask_grid_len(self):
        """Pergunta o tamanho do tabuleiro; ao cancelar, usa o padrão."""
        size = simpledialog.askinteger(
            "2048",
            f"Tamanho do tabuleiro ({c.GRID_LEN_MIN} a {c.GRID_LEN_MAX}):",
            parent=self.master,
            initialvalue=c.GRID_LEN,
            minvalue=c.GRID_LEN_MIN,
            maxvalue=c.GRID_LEN_MAX)
        self.master.focus_force()  # devolve o teclado à janela do jogo
        return size or c.GRID_LEN

    def init_grid(self):
        """Cria os widgets: o contador de movimentos e as células do tabuleiro.

        O contador fica na linha 0 da janela e o tabuleiro na linha 1.
        """
        colors = c.THEMES[self.theme]
        self.moves_label = Label(
            self,
            text="Movimentos: 0",
            font=c.FONT_MOVES,
            bg=colors["BACKGROUND_COLOR_MOVES"],
            fg=colors["FOREGROUND_COLOR_MOVES"],
            pady=c.MOVES_PADDING
        )
        self.moves_label.grid(row=0, column=0, sticky="ew")

        self.background = background = Frame(self, bg=colors["BACKGROUND_COLOR_GAME"], width=c.SIZE, height=c.SIZE)
        background.grid(row=1, column=0)

        # A fonte diminui conforme a grade cresce, para a janela manter
        # aproximadamente o mesmo tamanho.
        family, font_size, weight = c.FONT
        font = (family, font_size * 4 // self.grid_len, weight)

        for i in range(self.grid_len):
            grid_row = []
            for j in range(self.grid_len):
                cell = Frame(
                    background,
                    bg=colors["BACKGROUND_COLOR_CELL_EMPTY"],
                    width=c.SIZE / self.grid_len,
                    height=c.SIZE / self.grid_len
                )
                cell.grid(
                    row=i,
                    column=j,
                    padx=c.GRID_PADDING,
                    pady=c.GRID_PADDING
                )
                t = Label(
                    master=cell,
                    text="",
                    bg=colors["BACKGROUND_COLOR_CELL_EMPTY"],
                    justify=CENTER,
                    font=font,
                    width=5,
                    height=2)
                t.grid()
                grid_row.append(t)

            self.grid_cells.append(grid_row)

        # takefocus=0: o botão não rouba o teclado durante o jogo.
        self.theme_button = Button(
            self, text="Modo escuro", command=self.toggle_theme, takefocus=0)
        self.theme_button.grid(row=2, column=0, sticky="ew")

        restart_button = Button(
            self, text="Reiniciar", command=self.restart_game, takefocus=0)
        restart_button.grid(row=3, column=0, sticky="ew")

    def restart_game(self):
        """Começa uma nova partida, sem fechar a janela.

        Cria um novo tabuleiro, limpa o histórico, libera a mensagem de
        vitória ou derrota, zera o contador e redesenha a interface.
        """
        self.matrix = logic.new_game(self.grid_len)
        self.history_matrixs = []
        self.end_state_shown = False
        self.moves = 0
        self.update_moves()
        self.update_grid_cells()

    def toggle_theme(self):
        """Alterna entre o modo claro e o escuro e redesenha a janela."""
        self.theme = "dark" if self.theme == "light" else "light"
        colors = c.THEMES[self.theme]
        self.moves_label.configure(bg=colors["BACKGROUND_COLOR_MOVES"],
                                   fg=colors["FOREGROUND_COLOR_MOVES"])
        self.background.configure(bg=colors["BACKGROUND_COLOR_GAME"])
        for row in self.grid_cells:
            for label in row:
                label.master.configure(bg=colors["BACKGROUND_COLOR_CELL_EMPTY"])
        self.theme_button.configure(
            text="Modo claro" if self.theme == "dark" else "Modo escuro")
        self.update_grid_cells()

    def update_moves(self):
        """Atualiza o texto do contador com a quantidade atual de jogadas."""
        self.moves_label.configure(text="Movimentos: " + str(self.moves))

    def update_grid_cells(self):
        """Redesenha todas as células conforme o conteúdo de ``self.matrix``.

        Células com valor 0 ficam vazias; as demais mostram o número e usam
        as cores definidas em ``constants.py``.
        """
        colors = c.THEMES[self.theme]
        for i in range(self.grid_len):
            for j in range(self.grid_len):
                new_number = self.matrix[i][j]
                if new_number == 0:
                    self.grid_cells[i][j].configure(text="", bg=colors["BACKGROUND_COLOR_CELL_EMPTY"])
                else:
                    self.grid_cells[i][j].configure(
                        text=str(new_number),
                        bg=colors["BACKGROUND_COLOR_DICT"].get(
                            new_number, colors["BACKGROUND_COLOR_DICT"][65536]),
                        fg=colors["CELL_COLOR_DICT"].get(
                            new_number, colors["CELL_COLOR_DICT"][65536])
                    )
        self.update_idletasks()

    def key_down(self, event):
        """Trata uma tecla pressionada.

        - Escape: encerra o programa.
        - R: reinicia a partida.
        - B: desfaz a última jogada (e diminui o contador de movimentos).
        - Teclas de movimento: move as peças; se o tabuleiro mudou, sorteia
          uma nova peça, guarda o estado no histórico, soma 1 ao contador e
          verifica vitória ou derrota.
        """
        key = event.keysym
        print(event)
        if key == c.KEY_QUIT: exit()
        if key.lower() == c.KEY_RESTART:
            self.restart_game()
        elif key == c.KEY_BACK and self.history_matrixs:
            self.matrix = self.history_matrixs.pop()
            # Se a partida voltou a estar em andamento, o aviso pode reaparecer.
            if logic.game_state(self.matrix) == 'not over':
                self.end_state_shown = False
            self.update_grid_cells()
            # Desfazer uma jogada também desfaz a contagem dela.
            self.moves = max(0, self.moves - 1)
            self.update_moves()
            print('back on step total step:', len(self.history_matrixs))
        elif key in self.commands:
            previous = self.matrix  # os movimentos criam uma nova matriz
            self.matrix, done = self.commands[key](self.matrix)
            if done:
                self.matrix = logic.add_two(self.matrix)
                # guarda o estado anterior à jogada
                self.history_matrixs.append(previous)
                self.update_grid_cells()
                # Só conta a jogada se ela alterou o tabuleiro.
                self.moves += 1
                self.update_moves()
                state = logic.game_state(self.matrix)
                if state in ('win', 'lose') and not self.end_state_shown:
                    self.end_state_shown = True
                    messagebox.showinfo('2048', 'You Win!' if state == 'win' else 'You Lose!')

    def generate_next(self):
        """Coloca uma peça 2 em uma célula vazia sorteada (não usada no jogo)."""
        index = (gen(self.grid_len), gen(self.grid_len))
        while self.matrix[index[0]][index[1]] != 0:
            index = (gen(self.grid_len), gen(self.grid_len))
        self.matrix[index[0]][index[1]] = 2


game_grid = GameGrid()