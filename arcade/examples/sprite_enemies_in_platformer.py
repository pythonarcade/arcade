"""
Show how to do enemies in a platformer

Artwork from: https://kenney.nl
Tiled available from: https://www.mapeditor.org/

If Python and Arcade are installed, this example can be run from the command line with:
python -m arcade.examples.sprite_enemies_in_platformer
"""

import arcade

SPRITE_SCALING = 0.5
SPRITE_NATIVE_SIZE = 128
SPRITE_SIZE = int(SPRITE_NATIVE_SIZE * SPRITE_SCALING)

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Sprite Enemies in a Platformer Example"

# How many pixels to keep as a minimum margin between the character
# and the edge of the screen.
VIEWPORT_MARGIN = 40
RIGHT_MARGIN = 150

# Physics
MOVEMENT_SPEED = 5
JUMP_SPEED = 14
GRAVITY = 0.5


class GameView(arcade.View):
    """Main application class."""

    def __init__(self):
        """Initializer"""
        super().__init__()

        # Build the level once so we can reuse it when the player restarts.
        self.wall_list: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self.enemy_list: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()
        self.player_list: arcade.SpriteList[arcade.Sprite] = arcade.SpriteList()

        # Draw the walls on the bottom
        for x in range(0, WINDOW_WIDTH, SPRITE_SIZE):
            wall = arcade.Sprite(
                ":resources:images/tiles/grassMid.png",
                scale=SPRITE_SCALING,
            )

            wall.bottom = 0
            wall.left = x
            self.wall_list.append(wall)

        # Draw the platform
        for x in range(SPRITE_SIZE * 3, SPRITE_SIZE * 8, SPRITE_SIZE):
            wall = arcade.Sprite(
                ":resources:images/tiles/grassMid.png",
                scale=SPRITE_SCALING,
            )

            wall.bottom = SPRITE_SIZE * 3
            wall.left = x
            self.wall_list.append(wall)

        # Draw the crates
        for x in range(0, WINDOW_WIDTH, SPRITE_SIZE * 5):
            wall = arcade.Sprite(
                ":resources:images/tiles/boxCrate_double.png",
                scale=SPRITE_SCALING,
            )

            wall.bottom = SPRITE_SIZE
            wall.left = x
            self.wall_list.append(wall)

        # Only the enemy on the platform needs boundaries to keep it on the ledge.
        worm_image = ":resources:images/enemies/wormGreen.png"
        self.ground_enemy = arcade.Sprite(worm_image, scale=SPRITE_SCALING)
        self.platform_enemy = arcade.Sprite(worm_image, scale=SPRITE_SCALING)
        self.platform_enemy.boundary_right = SPRITE_SIZE * 8
        self.platform_enemy.boundary_left = SPRITE_SIZE * 3
        self.enemy_list.append(self.ground_enemy)
        self.enemy_list.append(self.platform_enemy)

        # -- Set up the player
        self.player_sprite = arcade.Sprite(
            ":resources:images/animated_characters/female_person/femalePerson_idle.png",
            scale=SPRITE_SCALING,
        )
        self.player_list.append(self.player_sprite)

        self.physics_engine = arcade.PhysicsEnginePlatformer(
            self.player_sprite,
            self.wall_list,
            gravity_constant=GRAVITY,
        )

        # Set the background color
        self.background_color = arcade.color.AMAZON
        self.game_over: bool
        self.setup()

    def setup(self) -> None:
        """Start a round. We call this helper ourselves at startup and on R."""
        self.game_over = False
        self.player_sprite.position = 64, 270
        self.player_sprite.velocity = 0, 0

        self.ground_enemy.bottom = SPRITE_SIZE
        self.ground_enemy.left = SPRITE_SIZE * 2
        self.platform_enemy.bottom = SPRITE_SIZE * 4
        self.platform_enemy.left = SPRITE_SIZE * 4
        for enemy in self.enemy_list:
            enemy.change_x = 2

    def on_draw(self):
        """
        Render the screen.
        """

        # This command has to happen before we start drawing
        self.clear()

        # Draw all the sprites.
        self.player_list.draw()
        self.wall_list.draw()
        self.enemy_list.draw()

        if self.game_over:
            arcade.draw_text(
                "GAME OVER, Press R to reset",
                self.center_x, self.center_y,
                font_size=30, anchor_x='center'
            )

    def on_key_press(self, key, modifiers):
        """Move, jump or restart the game."""
        if key == arcade.key.UP:
            if self.physics_engine.can_jump():
                self.player_sprite.change_y = JUMP_SPEED
        elif key == arcade.key.LEFT:
            self.player_sprite.change_x = -MOVEMENT_SPEED
        elif key == arcade.key.RIGHT:
            self.player_sprite.change_x = MOVEMENT_SPEED
        elif key == arcade.key.R:
            self.setup()

    def on_key_release(self, key, modifiers):
        """Stop moving when the player releases a direction key."""
        if key == arcade.key.LEFT or key == arcade.key.RIGHT:
            self.player_sprite.change_x = 0

    def on_update(self, delta_time):
        """ Movement and game logic """

        # Update the player based on the physics engine
        if not self.game_over:
            # Move the enemies
            self.enemy_list.update()

            # Check each enemy
            for enemy in self.enemy_list:
                # If the enemy hit a wall, reverse
                if len(arcade.check_for_collision_with_list(enemy, self.wall_list)) > 0:
                    enemy.change_x *= -1
                # If the enemy hit the left boundary, reverse
                elif enemy.boundary_left is not None and enemy.left < enemy.boundary_left:
                    enemy.change_x *= -1
                # If the enemy hit the right boundary, reverse
                elif enemy.boundary_right is not None and enemy.right > enemy.boundary_right:
                    enemy.change_x *= -1

            # Update the player using the physics engine
            self.physics_engine.update()

            # See if the player hit a worm. If so, game over.
            if len(arcade.check_for_collision_with_list(
                self.player_sprite,
                self.enemy_list,
            )) > 0:
                self.game_over = True


def main():
    """ Main function """
    window = arcade.Window(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
    game = GameView()

    window.show_view(game)
    arcade.run()


if __name__ == "__main__":
    main()
