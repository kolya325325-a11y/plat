"""Application entry point for Little Star."""

from platformer.game import Game


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
