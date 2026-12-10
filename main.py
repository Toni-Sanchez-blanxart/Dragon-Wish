import json

from dragonwish.model.models import Config


def main():
    print("Dragon Wish - primera fase (fitxers)")
    print(json.dumps(Config().to_dict(), indent=4))


if __name__ == "__main__":
    main()
