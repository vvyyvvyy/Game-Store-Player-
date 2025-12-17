
import time

def main():
    print("Welcome to My Dummy Game!")
    print("Loading assets...")
    time.sleep(1)
    print("Game Started!")
    for i in range(3):
        print(f"Round {i+1}...")
        time.sleep(0.5)
    print("Game Over! Thanks for playing.")

if __name__ == "__main__":
    main()
