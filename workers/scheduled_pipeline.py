import time
from workers.run_intelligence_pipeline import main


SYNC_INTERVAL_SECONDS = 60 * 60 * 6


if __name__ == "__main__":
    while True:
        main()
        print(f"Sleeping for {SYNC_INTERVAL_SECONDS} seconds...")
        time.sleep(SYNC_INTERVAL_SECONDS)
