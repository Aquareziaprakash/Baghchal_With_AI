#!/usr/bin/env python
from assets import Assets
from collections import namedtuple
from game import Game, Player
from agent import Agent
from tkinter import Tk, Label, Button, LabelFrame, Canvas, PhotoImage, NW, messagebox, Menu, Toplevel, ttk, Frame
import tkinter.font as tkFont


from utilities import *
from configparser import ConfigParser


parser = ConfigParser()


Move = namedtuple("Move", "x y")
################################ Add anythong you want to add ############

################################ END CODE ################################

class UI(object):
    
    def __init__(self, master):
        self.master = master

        # Initilize path to images sounds and assets
        self.assets = Assets()
        parser.read(self.assets.configuration_path)

        self.blank_img = PhotoImage(file=self.assets.blank_image_path)
        self.tiger_img = PhotoImage(file=self.assets.tiger_image_path)
        self.goat_img = PhotoImage(file=self.assets.goat_image_path)
        
        # Forest theme colors
        self.colors = {
            'forest_bg': '#2d5016',  # Deep forest green
            'forest_light': '#558b2f',  # Light forest green
            'bark': '#5d4037',  # Tree bark brown
            'grass': '#689f38',  # Grass green
            'dirt': '#8d6e63',  # Earth brown
            'wood': '#6d4c41',  # Wood brown
            'wood_light': '#a1887f',  # Light wood
            'sky': '#87ceeb',  # Sky blue
            'gold': '#ffc107',  # Golden yellow
            'house': '#8d6e63',  # Goat house brown
            'house_roof': '#5d4037',  # Roof color
            'text_light': '#ffffff',  # White text
            'text_dark': '#212121',  # Dark text
            'accent': '#4caf50',  # Accent green
            'accent_dark': '#1b5e20',  # Dark accent
        }
        
        # Beautiful fonts
        self.title_font = tkFont.Font(family="Arial", size=24, weight="bold")
        self.heading_font = tkFont.Font(family="Arial", size=16, weight="bold")
        self.body_font = tkFont.Font(family="Arial", size=12)
        self.label_font = tkFont.Font(family="Arial", size=14, weight="normal")

        self.game = Game()
        self.ai_turn = True
        self.ai_enabled = False
        self.graphic_board = None
        self.RECTANGLE_HEIGHT = self.RECTANGLE_WIDTH = None
        self.BOARD_HEIGHT = self.BOARD_WIDTH = None
        # Initialise all board parameters
        self.board_init()

        # Set Title window size
        self.ui_init()
        self.menu_init()

        # Make board frame with beautiful styling
        self.board_frame = LabelFrame(
            master, 
            text="🗺️ Game Board - The Ancient Forest",
            font=self.heading_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['gold'],
            relief="raised",
            bd=3
        )
        self.board_frame.grid(row=1, column=0, padx=15, pady=15, sticky="nsew")
        self.canv = None
        self.board_frame_init()

        self.turn_label = self.goats_killed_label = self.goats_in_hand_label = self.role = None
        self.details_frame = LabelFrame(
            master, 
            text="📊 Game Status",
            font=self.heading_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['gold'],
            relief="raised",
            bd=3
        )
        self.details_frame.grid(row=1, column=1, padx=15, pady=15, sticky="nsew")
        self.details_frame_init()
        
        # Create goat house area (reserve area)
        self.goat_house_frame = LabelFrame(
            master,
            text="🏠 Goat Reserve",
            font=self.heading_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['gold'],
            relief="raised",
            bd=3
        )
        self.goat_house_frame.grid(row=2, column=0, columnspan=2, padx=15, pady=10, sticky="ew")
        self.init_goat_house()

        # Event parameters
        self.move_from = Move(None, None)
        self.move_to = Move(None, None)
        self.object_to_be_moved = None
        self.selected = None
        
        # Animation parameters
        self.animation_speed = 1000  # milliseconds per frame (lower = slower)
        self.animation_steps = 100  # number of frames for animation
        self.animating = False
        self.animating_piece = None


    def new_game(self):
        # Safe reset without recreating the entire UI (prevents Tk crashes)
        self.game = Game()
        # Configure AI flags based on config
        if not self.game.is_two_player_mode():
            if self.game.ai == "Tiger":
                self.ai_turn = False
            elif self.game.ai == "Goat":
                self.ai_turn = True
            self.ai_enabled = True
        else:
            self.ai_enabled = False

        # Reset moves and selection
        self.reset_move_from_to()

        # Update labels
        self.update_detail_labels()
        # Update goat reserve label
        if hasattr(self, 'goat_reserve_label'):
            self.goat_reserve_label.configure(text=f"Reserve: {self.game.goats_in_hand} goats")

        # Clear and redraw board
        if self.canv:
            self.canv.delete("all")
            self.draw_forest_background()
        self.refresh_board()

    def is_goat_turn(self):
        return self.game.current_turn == "Goat"

    def is_tiger_turn(self):
        return not self.is_goat_turn()

    def change_settings(self):
        pass

    def reset_move_from_to(self):
        self.move_from = Move(None, None)
        self.move_to = Move(None, None)
        self.object_to_be_moved = None
        self.selected = None

    def refresh_board(self):
        self.canv.delete(self.selected)
        self.reset_move_from_to()
        if not self.animating:
            self.master.after(100, lambda: self.draw_board(self.game.grid))


    def update_detail_labels(self):
        turn_icon = "🐯" if self.game.current_turn == "Tiger" else "🐐"
        role_icon = "🤖" if self.game.role.get(self.game.current_turn) == "AI" else "👤"
        self.turn_label.configure(text=f"{turn_icon} Turn: {self.game.current_turn}")
        self.goats_in_hand_label.configure(text=f"🏠 Goats in Reserve: {self.game.goats_in_hand}")
        self.goats_killed_label.configure(text=f"💀 Goats Captured: {self.game.goats_killed}")
        self.role.configure(text=f"{role_icon} Role: {self.game.role.get(self.game.current_turn)}")
        
        # Update goat reserve label if it exists
        if hasattr(self, 'goat_reserve_label'):
            self.goat_reserve_label.configure(text=f"Reserve: {self.game.goats_in_hand} goats")

    def make_goat_move(self, obj, object_to_be_moved_tag):
        clicked_object_tag = self.canv.itemconfigure(obj).get('tags')[4].split()[0]
        # If goat is in hand
        if self.game.goats_in_hand:
            # Get Graphics Coordinate and convert to index
            x, y = Move(*self.canv.coords(obj))
            row_1, col_1 = graphics_coordinates_to_index(self.graphic_board, x, y)
            # If clicked location is vacant
            if self.game.grid[row_1][col_1] == '_':
                self.game.grid[row_1][col_1] = 'G'
                # Switch Turn and update details
                self.game.goats_in_hand -= 1
                self.game.switch_turn()
                self.update_detail_labels()
                self.ai_turn = not self.ai_turn
            self.refresh_board()
        # If no goat is left in hand the move goats on board
        else:
            # Get from location for goat
            if clicked_object_tag.startswith(self.game.current_turn[0].lower()) and self.move_from == (None, None):
                self.get_from_coordinates(obj, clicked_object_tag)

            # Move is possible
            elif object_to_be_moved_tag != "blank" and self.move_to == (None, None):
                self.move_to = Move(*self.canv.coords(obj))

                if self.move_from != self.move_to:
                    row_1, col_1 = graphics_coordinates_to_index(self.graphic_board, *self.move_from)
                    row_2, col_2 = graphics_coordinates_to_index(self.graphic_board, *self.move_to)

                    # Move to next Position
                    if is_reachable(row_1, col_1, row_2, col_2) and self.game.grid[row_2][col_2] == '_':
                        self.move_to_next_cell(object_to_be_moved_tag, row_1, col_1, row_2, col_2, animate=True)
                        # Delay turn switch to allow animation
                        def delayed_turn_switch():
                            self.game.switch_turn()
                            self.update_detail_labels()
                            self.ai_turn = not self.ai_turn
                            self.refresh_board()
                        self.master.after(self.animation_steps * self.animation_speed + 200, delayed_turn_switch)
                        return
                self.refresh_board()
            else:
                # From and to same
                self.refresh_board()

    def get_from_coordinates(self, obj, clicked_object_tag):
        self.move_from = Move(*self.canv.coords(obj))
        self.object_to_be_moved = obj
        bbox = self.canv.bbox(clicked_object_tag)
        # Enhanced selection highlight with forest-themed colors
        # Shadow
        self.canv.create_rectangle(
            (bbox[0]+3, bbox[1]+3), (bbox[2]+3, bbox[3]+3),
            outline=self.colors['bark'], 
            width=5, 
            tag="selected"
        )
        # Main highlight (golden/yellow for visibility)
        self.selected = self.canv.create_rectangle(
            bbox,
            outline=self.colors['gold'],
            width=4,
            tag="selected",
            dash=(5, 5)  # Dashed line for elegant look
        )

    def make_eat_move(self, object_to_be_moved_tag, row_1, col_1, row_2, col_2, animate=True):
        goat_x, goat_y = locate_goat_to_be_eaten(self.game.grid, row_1, col_1, row_2, col_2)
        
        # Update game grid immediately
        self.game.grid[row_1][col_1] = '_'
        self.game.grid[goat_x][goat_y] = '_'
        self.game.grid[row_2][col_2] = object_to_be_moved_tag[0].upper()
        self.game.goats_killed += 1
        
        if animate and not self.animating:
            from_pos = self.graphic_board[row_1][col_1]
            to_pos = self.graphic_board[row_2][col_2]
            goat_pos = self.graphic_board[goat_x][goat_y]
            
            # Find goat item to remove
            goat_items = self.canv.find_withtag("goat_*")
            goat_item = None
            for item in goat_items:
                coords = self.canv.coords(item)
                if abs(coords[0] - goat_pos[0]) < 10 and abs(coords[1] - goat_pos[1]) < 10:
                    goat_item = item
                    break
            
            def on_animation_complete():
                # Remove goat
                if goat_item:
                    self.canv.delete(goat_item)
                # Redraw board
                self.master.after(100, lambda: self.draw_board(self.game.grid))
            
            # Animate tiger movement
            self.animate_piece_move(from_pos, to_pos, None, object_to_be_moved_tag[0].lower(), on_animation_complete)
        else:
            self.refresh_board()


    def animate_piece_move(self, from_pos, to_pos, piece_image, piece_tag, callback=None):
        """Animate piece movement from from_pos to to_pos"""
        if self.animating:
            return
        
        self.animating = True
        from_x, from_y = from_pos
        to_x, to_y = to_pos
        
        # Find existing piece on canvas
        piece_id = None
        if piece_tag.startswith('t'):
            items = self.canv.find_withtag("tiger_*")
            for item in items:
                coords = self.canv.coords(item)
                if abs(coords[0] - from_x) < 10 and abs(coords[1] - from_y) < 10:
                    piece_id = item
                    break
        else:
            items = self.canv.find_withtag("goat_*")
            for item in items:
                coords = self.canv.coords(item)
                if abs(coords[0] - from_x) < 10 and abs(coords[1] - from_y) < 10:
                    piece_id = item
                    break
        
        if not piece_id:
            self.animating = False
            if callback:
                callback()
            return
        
        dx = (to_x - from_x) / self.animation_steps
        dy = (to_y - from_y) / self.animation_steps
        
        current_step = [0]  # Use list to make it mutable in closure
        
        def animate():
            if current_step[0] < self.animation_steps:
                # Move the piece
                move_x = from_x + dx * current_step[0]
                move_y = from_y + dy * current_step[0]
                self.canv.coords(piece_id, move_x, move_y)
                
                current_step[0] += 1
                self.master.after(self.animation_speed, animate)
            else:
                # Animation complete - ensure piece is at exact destination
                self.canv.coords(piece_id, to_x, to_y)
                self.animating = False
                if callback:
                    callback()
        
        animate()
    
    def move_to_next_cell(self, object_to_be_moved_tag, row_1, col_1, row_2, col_2, animate=True):
        # Get graphics coordinates
        from_pos = self.graphic_board[row_1][col_1]
        to_pos = self.graphic_board[row_2][col_2]
        
        # Update game grid immediately (for validation)
        old_from = self.game.grid[row_1][col_1]
        old_to = self.game.grid[row_2][col_2]
        self.game.grid[row_1][col_1] = '_'
        self.game.grid[row_2][col_2] = object_to_be_moved_tag[0].upper()
        
        if animate and not self.animating:
            def on_animation_complete():
                # Redraw board after animation
                self.master.after(100, lambda: self.draw_board(self.game.grid))
            
            self.animate_piece_move(from_pos, to_pos, None, object_to_be_moved_tag[0].lower(), on_animation_complete)
        else:
            # Non-animated - just refresh
            self.refresh_board()

    def make_tiger_move(self, obj, object_to_be_moved_tag):
        clicked_object_tag = self.canv.itemconfigure(obj).get('tags')[4].split()[0]

        if clicked_object_tag.startswith(self.game.current_turn[0].lower()) and self.move_from == (None, None):
            self.get_from_coordinates(obj, clicked_object_tag)

         # Move is possible
        elif object_to_be_moved_tag != "blank" and self.move_to == (None, None):
            self.move_to = Move(*self.canv.coords(obj))

            if self.move_from != self.move_to:
                row_1, col_1 = graphics_coordinates_to_index(self.graphic_board, *self.move_from)
                row_2, col_2 = graphics_coordinates_to_index(self.graphic_board, *self.move_to)

                # Normal Move
                if is_reachable(row_1, col_1, row_2, col_2) and self.game.grid[row_2][col_2] == '_':
                    self.move_to_next_cell(object_to_be_moved_tag, row_1, col_1, row_2, col_2, animate=True)
                    def delayed_turn_switch():
                        self.game.switch_turn()
                        self.update_detail_labels()
                        self.ai_turn = not self.ai_turn
                        self.refresh_board()
                    self.master.after(self.animation_steps * self.animation_speed + 200, delayed_turn_switch)
                    return
                # Eat move
                elif is_reachable_to_eat(self.game.grid, row_1, col_1, row_2, col_2) and self.game.grid[row_2][col_2] == '_':
                    self.make_eat_move(object_to_be_moved_tag, row_1, col_1, row_2, col_2, animate=True)
                    def delayed_turn_switch_eat():
                        self.game.switch_turn()
                        self.update_detail_labels()
                        self.ai_turn = not self.ai_turn
                        self.refresh_board()
                    self.master.after(self.animation_steps * self.animation_speed + 300, delayed_turn_switch_eat)
                    return
            self.refresh_board()
        else:
            # From and to same
            self.refresh_board()

    def onObjectClick(self, event):
        obj = event.widget.find_closest(event.x, event.y, halo=5)
        object_to_be_moved_tag = "blank"
        if self.object_to_be_moved is not None:
            object_to_be_moved_tag = self.canv.itemconfigure(self.object_to_be_moved).get('tags')[4].split()[
                0]
            if object_to_be_moved_tag.startswith("blank"):
                object_to_be_moved_tag = "blank"

        if self.ai_enabled and self.ai_turn:
           pass
        else:
            if self.is_goat_turn():
                self.make_goat_move(obj, object_to_be_moved_tag)
            else:
                self.make_tiger_move(obj, object_to_be_moved_tag)

    def board_init(self):

        self.RECTANGLE_HEIGHT = self.RECTANGLE_WIDTH = 150
        self.BOARD_HEIGHT = self.BOARD_WIDTH = 600

        self.graphic_board = [
            [(20, 10), (170, 10), (320, 10), (470, 10), (620, 10)],
            [(20, 160), (170, 160), (320, 160), (470, 160), (620, 160)],
            [(20, 310), (170, 310), (320, 310), (470, 310), (620, 310)],
            [(20, 460), (170, 460), (320, 460), (470, 460), (620, 460)],
            [(20, 600), (170, 600), (320, 600), (470, 600), (620, 600)],
        ]

    def make_ai_move(self):
        ag = Agent(self.game.grid, self.game.current_turn, self.game.goats_in_hand, self.game.goats_killed, self.game.depth)
        # Add delay to make AI thinking visible
        self.master.after(500, lambda: self._execute_ai_move(ag))
    
    def _execute_ai_move(self, ag):
        ag.make_best_move()
        self.game.goats_killed = ag.dead_goats
        self.game.goats_in_hand = ag.goats_in_hand
        self.game.grid = ag.board
        self.game.switch_turn()
        self.ai_turn = not self.ai_turn
        self.update_detail_labels()
        self.refresh_board()

    def draw_forest_background(self):
        """Draw a richer forest-themed background with layered trees and ground details"""
        # Ground gradient (stripes of slightly different greens)
        height = 700
        for i, color in enumerate([self.colors['grass'], '#5b8f33', '#6ea33d', '#608f37']):
            self.canv.create_rectangle(0, i*(height//4), 800, (i+1)*(height//4), fill=color, outline="")

        # Helper to draw one tree with layered canopy
        def draw_tree(base_x, base_y, trunk_h=80, trunk_w=10, canopy_w=70, layers=3):
            # Trunk
            self.canv.create_rectangle(
                base_x, base_y - trunk_h, base_x + trunk_w, base_y,
                fill=self.colors['bark'], outline=self.colors['wood']
            )
            # Canopy layers (wider at bottom)
            for l in range(layers):
                w = canopy_w - l * 12
                h = int(canopy_w * 0.6) - l * 8
                cx = base_x + trunk_w // 2
                cy = base_y - trunk_h - l * 18
                self.canv.create_oval(
                    cx - w//2, cy - h//2, cx + w//2, cy + h//2,
                    fill=self.colors['accent_dark'], outline=self.colors['forest_bg'], width=2
                )
                # Highlight rim
                self.canv.create_oval(
                    cx - w//2 + 3, cy - h//2 + 3, cx + w//2 - 3, cy + h//2 - 3,
                    outline=self.colors['forest_light']
                )

        # Place trees around edges for depth
        tree_specs = [
            (25, 680, 90, 12, 90, 4), (60, 620, 70, 10, 70, 3), (30, 400, 80, 10, 80, 4),
            (730, 660, 95, 12, 95, 4), (700, 520, 75, 10, 75, 3), (730, 120, 85, 10, 85, 4),
            (40, 140, 70, 10, 70, 3)
        ]
        for x, y, th, tw, cw, ly in tree_specs:
            draw_tree(x, y, th, tw, cw, ly)

        # Add stones/logs for realism
        def draw_stone(x, y, w, h):
            self.canv.create_oval(x, y, x+w, y+h, fill="#7f8c8d", outline="#616a6b")
        draw_stone(200, 650, 30, 18)
        draw_stone(240, 660, 22, 14)
        draw_stone(500, 90, 26, 16)

        # Small logs
        self.canv.create_rectangle(600, 640, 650, 655, fill=self.colors['wood'], outline=self.colors['bark'])
        self.canv.create_rectangle(620, 648, 670, 663, fill=self.colors['wood_light'], outline=self.colors['bark'])

    def create_grass_and_wind(self):
        """Create small grass blades and animate slight wind sway"""
        import random
        # Remove old if any
        self.canv.delete('grass')
        self.grass_items = []
        # Create blades across board area
        for i in range(60):
            x = random.randint(80, 680)
            y = random.randint(120, 660)
            h = random.randint(6, 12)
            blade = self.canv.create_line(x, y, x+2, y-h, fill='#3c7a1a', width=2, tags=('grass',))
            self.grass_items.append(blade)
        self.wind_dir = 1
        self._animate_wind()

    def _animate_wind(self):
        if not hasattr(self, 'grass_items'):
            return
        # Slight sway left-right
        offset = 1 if self.wind_dir > 0 else -1
        for blade in self.grass_items:
            x1, y1, x2, y2 = self.canv.coords(blade)
            self.canv.coords(blade, x1, y1, x2+offset, y2)
        # Flip direction gradually
        if not hasattr(self, 'wind_ticks'):
            self.wind_ticks = 0
        self.wind_ticks += 1
        if self.wind_ticks % 40 == 0:
            self.wind_dir *= -1
        # Schedule next frame
        self.master.after(120, self._animate_wind)
    
    def init_goat_house(self):
        """Create visual goat house/reserve area"""
        house_canvas = Canvas(
            self.goat_house_frame,
            width=800,
            height=120,
            bg=self.colors['grass'],
            highlightthickness=2,
            highlightbackground=self.colors['house']
        )
        house_canvas.grid(row=0, column=0, padx=10, pady=10)
        
        # Draw house structure
        house_x, house_y = 50, 30
        
        # House base
        house_canvas.create_rectangle(
            house_x, house_y, house_x+120, house_y+60,
            fill=self.colors['house'],
            outline=self.colors['bark'],
            width=3
        )
        
        # Roof (triangle)
        roof_points = [
            house_x-10, house_y,
            house_x+60, house_y-30,
            house_x+130, house_y
        ]
        house_canvas.create_polygon(
            roof_points,
            fill=self.colors['house_roof'],
            outline=self.colors['bark'],
            width=2
        )
        
        # Door
        house_canvas.create_rectangle(
            house_x+45, house_y+30, house_x+75, house_y+60,
            fill=self.colors['wood'],
            outline=self.colors['bark'],
            width=2
        )
        
        # Window
        house_canvas.create_oval(
            house_x+15, house_y+15, house_x+35, house_y+35,
            fill=self.colors['sky'],
            outline=self.colors['bark'],
            width=2
        )
        
        # Label
        house_canvas.create_text(
            house_x+60, house_y+80,
            text="🐐 Goat Reserve 🐐",
            font=self.heading_font,
            fill=self.colors['text_dark']
        )
        
        # Reserve counter display
        self.goat_reserve_label = Label(
            self.goat_house_frame,
            text=f"Reserve: {self.game.goats_in_hand} goats",
            font=self.label_font,
            bg=self.colors['grass'],
            fg=self.colors['bark']
        )
        self.goat_reserve_label.grid(row=0, column=1, padx=20)
        
        # Update frame background
        self.goat_house_frame.configure(bg=self.colors['forest_bg'])
        
        self.house_canvas = house_canvas
    
    def draw_board(self, board):
        def draw_lines():
            line_coordinates = [[(x, y), (x + self.BOARD_WIDTH, y + self.BOARD_HEIGHT)],
                                [(x + self.BOARD_WIDTH // 2, y),
                                 (x + self.BOARD_WIDTH, y + self.BOARD_HEIGHT // 2)],
                                [(x, y + self.BOARD_HEIGHT), (x + self.BOARD_WIDTH, y)],
                                [(x, y + self.BOARD_HEIGHT // 2), (x + self.BOARD_WIDTH // 2, y)],
                                [(x, y + self.BOARD_HEIGHT // 2),
                                 (x + self.BOARD_WIDTH // 2, y + self.BOARD_HEIGHT)],
                                [(x + self.BOARD_WIDTH // 2, y + self.BOARD_WIDTH),
                                 (x + self.BOARD_WIDTH, y + self.BOARD_HEIGHT // 2)],
                                ]
            # Draw Lines with forest-themed colors and shadow
            for (x1, y1), (x2, y2) in line_coordinates:
                # Draw shadow (darker brown)
                self.canv.create_line(
                    (x1+3, y1+3), (x2+3, y2+3), 
                    width=10, 
                    fill=self.colors['bark'],
                    capstyle='round'
                )
                # Draw main line (wood color)
                self.canv.create_line(
                    (x1, y1), (x2, y2), 
                    width=8, 
                    fill=self.colors['wood'],
                    capstyle='round',
                    smooth=True
                )

        def draw_boxes():
            for i in range(4):
                for j in range(4):
                    bottom_corner_coordinates = (x + i * self.RECTANGLE_WIDTH, y + j * self.RECTANGLE_HEIGHT)
                    top_corner_coordinates = (
                        x + (i + 1) * self.RECTANGLE_WIDTH, y + (j + 1) * self.RECTANGLE_HEIGHT)
                    # Draw shadow with forest colors
                    self.canv.create_rectangle(
                        (bottom_corner_coordinates[0]+3, bottom_corner_coordinates[1]+3),
                        (top_corner_coordinates[0]+3, top_corner_coordinates[1]+3),
                        width=10,
                        outline=self.colors['bark'],
                        fill='',  # Transparent
                        stipple='gray25'  # Slight transparency effect
                    )
                    # Draw main rectangle (wood border)
                    self.canv.create_rectangle(
                        bottom_corner_coordinates, 
                        top_corner_coordinates,
                        width=7,
                        outline=self.colors['wood'],
                        fill=''  # Keep transparent for grass background
                    )

        def place_objects():
            tiger_cnt, goat_cnt, blank_cnt = 0, 0, 0
            for i in range(5):
                for j in range(5):
                    x1, y1 = self.graphic_board[i][j]
                    if board[i][j] == 'T':
                        tiger = self.canv.create_image(x1, y1, image=self.tiger_img, anchor=NW,
                                                  tag="tiger_" + str(tiger_cnt))
                        self.canv.tag_bind(tiger, '<Button-1>', self.onObjectClick)
                        tiger_cnt += 1

                    elif board[i][j] == 'G':
                        goat = self.canv.create_image(x1, y1, image=self.goat_img, anchor=NW,
                                                 tag="goat_" + str(goat_cnt))
                        self.canv.tag_bind(goat, '<Button-1>', self.onObjectClick)
                        goat_cnt += 1
                    else:
                        blank = self.canv.create_image(x1, y1, image=self.blank_img, anchor=NW,
                                                  tag="blank_" + str(blank_cnt))
                        self.canv.tag_bind(blank, '<Button-1>', self.onObjectClick)

                        blank_cnt += 1

        # CLear the canvas first
        self.canv.delete("all")
        
        # Redraw forest background and grass
        self.draw_forest_background()
        self.create_grass_and_wind()
        
        # Handle AI move if it's AI's turn
        if self.ai_enabled and self.ai_turn and not self.animating:
            self.make_ai_move()
            # Turn switching will happen after AI move completes in _execute_ai_move
            # Still draw the current board state
        x = y = 50

        draw_lines()
        draw_boxes()
        place_objects()

        if self.game.is_game_over():
            messagebox.showinfo("Game Over", f"{self.game.winner} wins the game")
            self.master.destroy()

    def board_frame_init(self):
        # Forest-themed board with gradient effect
        self.canv = Canvas(
            self.board_frame, 
            width=700, 
            height=700, 
            bg='#689f38',  # Grass green
            highlightthickness=5, 
            highlightbackground=self.colors['bark'],
            highlightcolor=self.colors['accent']
        )
        self.canv.grid(row=0)
        
        # Draw forest background pattern
        self.draw_forest_background()
        # Create grass + wind animation
        self.create_grass_and_wind()

    def settings(self):
        setting_window = Toplevel(self.master)
        setting_window.title("⚙️ Game Settings")
        setting_window.geometry("500x600")
        setting_window.configure(bg=self.colors['forest_bg'])

        setting_window.transient(self.master)
        setting_window.grab_set()
        
        # Beautiful title frame
        title_frame = Frame(setting_window, bg=self.colors['forest_bg'], height=80)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = Label(
            title_frame,
            text="⚙️ Game Settings",
            font=self.title_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['gold']
        )
        title_label.pack(pady=10)
        
        # Main content frame with forest background
        content_frame = Frame(setting_window, bg=self.colors['forest_bg'])
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Goat selection section
        goat_section = Frame(content_frame, bg=self.colors['bark'], relief="raised", bd=3)
        goat_section.pack(fill="x", pady=15, padx=10)
        
        goat_label = Label(
            goat_section, 
            text="🐐 Goat Player",
            font=self.heading_font,
            bg=self.colors['bark'],
            fg=self.colors['gold'],
            pady=15
        )
        goat_label.pack()
        
        goat_inner = Frame(goat_section, bg=self.colors['bark'])
        goat_inner.pack(pady=10, padx=20)
        
        options_1 = ttk.Combobox(
            goat_inner,
            state="readonly",
            width=20,
            font=self.body_font,
            values=["Human 👤", "AI 🤖"]
        )
        options_1.pack(pady=10)
        
        options_1_current = parser.get("settings", "Goat")
        options_1_values = ["Human 👤", "AI 🤖"]
        if options_1_current == "AI":
            options_1.current(1)
        else:
            options_1.current(0)

        # Tiger selection section
        tiger_section = Frame(content_frame, bg=self.colors['bark'], relief="raised", bd=3)
        tiger_section.pack(fill="x", pady=15, padx=10)
        
        tiger_label = Label(
            tiger_section,
            text="🐯 Tiger Player",
            font=self.heading_font,
            bg=self.colors['bark'],
            fg=self.colors['gold'],
            pady=15
        )
        tiger_label.pack()
        
        tiger_inner = Frame(tiger_section, bg=self.colors['bark'])
        tiger_inner.pack(pady=10, padx=20)
        
        options_2 = ttk.Combobox(
            tiger_inner,
            state="readonly",
            width=20,
            font=self.body_font,
            values=["Human 👤", "AI 🤖"]
        )
        options_2.pack(pady=10)

        options_2_current = parser.get("settings", "Tiger")
        if options_2_current == "AI":
            options_2.current(1)
        else:
            options_2.current(0)

        # Difficulty selection section
        difficulty_section = Frame(content_frame, bg=self.colors['bark'], relief="raised", bd=3)
        difficulty_section.pack(fill="x", pady=15, padx=10)
        
        difficulty_label = Label(
            difficulty_section,
            text="🎯 AI Difficulty",
            font=self.heading_font,
            bg=self.colors['bark'],
            fg=self.colors['gold'],
            pady=15
        )
        difficulty_label.pack()
        
        difficulty_inner = Frame(difficulty_section, bg=self.colors['bark'])
        difficulty_inner.pack(pady=10, padx=20)
        
        difficulty_options = ttk.Combobox(
            difficulty_inner,
            state="readonly",
            width=20,
            font=self.body_font,
            values=["Easy 🌿", "Medium 🌳", "Hard 🌲"]
        )
        difficulty_options.pack(pady=10)

        difficulty_current = parser.get("settings", "difficulty")
        diff_map = {"Easy": 0, "Medium": 1, "Hard": 2}
        difficulty_options.current(diff_map.get(difficulty_current, 1))

        # Beautiful button frame
        button_frame = Frame(content_frame, bg=self.colors['forest_bg'])
        button_frame.pack(pady=30)
        
        # Styled save button
        save_btn = Button(
            button_frame,
            text="💾 Save Settings",
            font=self.heading_font,
            bg=self.colors['accent'],
            fg=self.colors['text_light'],
            activebackground=self.colors['accent_dark'],
            activeforeground=self.colors['text_light'],
            relief="raised",
            bd=5,
            padx=30,
            pady=15,
            cursor="hand2",
            command=lambda: self.save_settings(options_1, options_2, difficulty_options)
        )
        save_btn.pack(side="left", padx=10)
        
        # Cancel button
        cancel_btn = Button(
            button_frame,
            text="❌ Cancel",
            font=self.body_font,
            bg=self.colors['bark'],
            fg=self.colors['text_light'],
            activebackground=self.colors['wood'],
            activeforeground=self.colors['text_light'],
            relief="raised",
            bd=3,
            padx=20,
            pady=10,
            cursor="hand2",
            command=setting_window.destroy
        )
        cancel_btn.pack(side="left", padx=10)

    def save_settings(self, options_1, options_2, difficulty_options):
        # Extract values from combo boxes (remove emojis)
        goat_val = options_1.get().split()[0]  # Get "Human" or "AI"
        tiger_val = options_2.get().split()[0]
        difficulty_val = difficulty_options.get().split()[0]
        
        parser["settings"]["Goat"] = goat_val
        parser["settings"]["Tiger"] = tiger_val
        parser["settings"]["difficulty"] = difficulty_val

        with open(self.assets.configuration_path, "w") as f:
            parser.write(f)
        
        # Beautiful success message
        success_window = Toplevel()
        success_window.title("✓ Success")
        success_window.geometry("400x200")
        success_window.configure(bg=self.colors['accent'])
        success_window.transient(self.master)
        
        msg = Label(
            success_window,
            text="✓ Settings Saved Successfully!\n\nRestart the game to apply changes.",
            font=self.heading_font,
            bg=self.colors['accent'],
            fg=self.colors['text_light'],
            justify="center"
        )
        msg.pack(expand=True, fill="both", padx=20, pady=20)
        
        ok_btn = Button(
            success_window,
            text="OK",
            font=self.body_font,
            bg=self.colors['accent_dark'],
            fg=self.colors['text_light'],
            command=success_window.destroy,
            padx=20,
            pady=5
        )
        ok_btn.pack(pady=10)

    def menu_init(self):
        menubar = Menu(self.master, bg=self.colors['forest_bg'], fg=self.colors['gold'])
        menubar.add_command(label="🆕 New Game", command=self.new_game, font=self.body_font)
        menubar.add_command(label="⚙️ Settings", command=self.settings, font=self.body_font)
        menubar.add_separator()
        menubar.add_command(label="❌ Quit", command=self.master.quit, font=self.body_font)

        # display the menu
        self.master.config(menu=menubar)

    def details_frame_init(self):
        # Configure frame background
        self.details_frame.configure(bg=self.colors['forest_bg'])
        
        # Turn Label with icon
        turn_icon = "🐯" if self.game.current_turn == "Tiger" else "🐐"
        self.turn_label = Label(
            self.details_frame, 
            text=f"{turn_icon} Turn: {self.game.current_turn}",
            font=self.label_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['gold'],
            pady=10,
            padx=15
        )
        self.turn_label.grid(row=0, column=0, sticky="ew", padx=10, pady=5)

        # Player Role
        role_icon = "🤖" if self.game.role.get(self.game.current_turn) == "AI" else "👤"
        self.role = Label(
            self.details_frame,
            text=f"{role_icon} Role: {self.game.role.get(self.game.current_turn)}",
            font=self.label_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['forest_light'],
            pady=10,
            padx=15
        )
        self.role.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        
        # Goats killed
        self.goats_killed_label = Label(
            self.details_frame, 
            text=f"💀 Goats Captured: {self.game.goats_killed}",
            font=self.label_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['text_light'],
            pady=10,
            padx=15
        )
        self.goats_killed_label.grid(row=2, column=0, sticky="ew", padx=10, pady=5)

        # Goats in hand
        self.goats_in_hand_label = Label(
            self.details_frame, 
            text=f"🏠 Goats in Reserve: {self.game.goats_in_hand}",
            font=self.label_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['forest_light'],
            pady=10,
            padx=15
        )
        self.goats_in_hand_label.grid(row=3, column=0, sticky="ew", padx=10, pady=5)
        
        # Add decorative separator
        separator = Frame(self.details_frame, height=2, bg=self.colors['bark'])
        separator.grid(row=4, column=0, sticky="ew", padx=20, pady=10)

    def ui_init(self):
        """
        Set windows title and sizes, icons
        """
        self.master.title("🐯 Baghchal - The Forest Game 🐐")
        self.master.geometry("1200x800")
        self.master.resizable(True, True)
        self.master.configure(bg=self.colors['forest_bg'])
        
        
        # Create beautiful title frame with forest background
        title_frame = Frame(self.master, bg=self.colors['forest_bg'], height=80)
        title_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=0, pady=0)
        title_frame.grid_propagate(False)
        
        # Title with beautiful styling
        title_label = Label(
            title_frame, 
            text="🐯 BAGHCHAL - The Forest Battle 🐐",
            font=self.title_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['gold'],
            pady=20
        )
        title_label.pack()
        
        # Subtitle
        subtitle = Label(
            title_frame,
            text="Tigers vs Goats in the Ancient Forest",
            font=self.body_font,
            bg=self.colors['forest_bg'],
            fg=self.colors['forest_light']
        )
        subtitle.pack()

    # def __init__(self, master):
    #     self.master = master
    #     self.master.title("Adjustable Game Window")

    #     # Make the window resizable
    #     self.master.geometry("600x600")
    #     self.master.resizable(True, True)

    #     # Create a canvas to draw game elements
    #     self.canvas = Tk.Canvas(self.master, bg="white")
    #     self.canvas.pack(fill=Tk.BOTH, expand=True)

    #     # Bind the configure event to handle window resizing
    #     self.master.bind('<Configure>', self.on_resize)

    #     # Draw initial game elements
    #     self.draw_game_elements()

    # def draw_game_elements(self):
    #     # Example game elements (a grid)
    #     self.canvas.delete("all")
    #     width = self.canvas.winfo_width()
    #     height = self.canvas.winfo_height()

    #     # Draw a simple grid
    #     rows = 10
    #     cols = 10
    #     cell_width = width // cols
    #     cell_height = height // rows

    #     for i in range(rows):
    #         for j in range(cols):
    #             x1 = j * cell_width
    #             y1 = i * cell_height
    #             x2 = x1 + cell_width
    #             y2 = y1 + cell_height
    #             self.canvas.create_rectangle(x1, y1, x2, y2, outline="black")

    # def on_resize(self, event):
    #     # Handle window resizing
    #     self.draw_game_elements()

    # def refresh_board(self):
    #     self.master.after(100, lambda: self.draw_board(self.game.grid))  # Fix: use lambda

    # # Other methods...
root = Tk()
my_gui = UI(root)
my_gui.new_game()
root.mainloop()