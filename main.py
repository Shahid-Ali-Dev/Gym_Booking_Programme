from selenium import webdriver
import os
import time
from dotenv import load_dotenv
from selenium.common import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# Load environment variables
load_dotenv()

# Browser setup
chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)
user_data_dir = os.path.join(os.getcwd(), "chrome_profile")
chrome_options.add_argument(f"--user-data-dir={user_data_dir}")
driver = webdriver.Chrome(options=chrome_options)

# Data storage
already_booked = []
already_waitlisted = []
new_bookings = []
new_waitlists = []

booking_count = 0
waitlist_count = 0
target_time = "6:00 PM"

def retry(func, retries=7, description=None):
    """Retry a function multiple times on error."""
    for attempt in range(retries):
        try:
            if description:
                print(f"{description} Attempt {attempt+1}/{retries}")
            return func()
        except (TimeoutError, WebDriverException) as e:
            print(f"⚠ Error: {e}\nRetrying...")
            time.sleep(2)
    raise Exception(f"❌ Failed after {retries} attempts: {description or func.__name__}")

def login():
    """Log into the gym booking site."""
    driver.get("https://appbrewery.github.io/gym/")
    driver.find_element(By.XPATH, '//*[@id="home-page"]/section[1]/div/div/a[1]/button').click()
    driver.find_element(By.ID, "email-input").send_keys(os.getenv("email"))
    driver.find_element(By.NAME, "password").send_keys(os.getenv("pass"))
    driver.find_element(By.ID, "submit-button").click()
    WebDriverWait(driver, 10).until(EC.presence_of_element_located(
        (By.XPATH, '//*[@id="schedule-page"]/h1')
    ))
    print("✅ Successfully Logged in")

def click_until_booked_or_waitlisted(status, card):
    """Click the booking button until status changes to Booked or Waitlisted."""
    while status not in ["Booked", "Waitlisted"]:
        click_booking_button(card)
        time.sleep(1)
        status = card.find_element(By.TAG_NAME, "button").text

def click_booking_button(card):
    """Click the booking/waitlist button for a class card."""
    button = card.find_element(By.CSS_SELECTOR, '.ClassCard_cardActions__tVZBm')
    WebDriverWait(driver, 5).until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, '.ClassCard_cardActions__tVZBm')
    ))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
    button.click()

def book_classes():
    """Go through the schedule and book/waitlist classes at target time."""
    retry(login, description="Logging into the gym website")
    global booking_count, waitlist_count

    total_day_groups = len(driver.find_elements(By.CLASS_NAME, 'Schedule_dayGroup__y79__'))

    for i in range(total_day_groups):
        day_groups = driver.find_elements(By.CLASS_NAME, 'Schedule_dayGroup__y79__')
        group = day_groups[i]

        date_text = group.find_element(By.CLASS_NAME, 'Schedule_dayTitle__YBybs').text
        if date_text.split()[0] in ["Today", "Tomorrow"]:
            display_date = " ".join(date_text.split()[1:]).strip("()")
        else:
            display_date = date_text

        if display_date[:3] in ("Tue", "Thu"):
            class_cards = group.find_elements(By.CLASS_NAME, 'ClassCard_card__KpCx5')

            for card in class_cards:
                time_text = card.find_element(By.TAG_NAME, "p").text.replace("Time: ", "").strip()
                status = card.find_element(By.TAG_NAME, "button").text
                class_name = card.find_element(By.TAG_NAME, "h3").text

                if time_text == target_time:
                    schedule_label = f"{class_name} on {display_date}"
                    if status == "Booked":
                        already_booked.append(schedule_label)
                        print(f"Already booked: {schedule_label}")
                    elif status == "Waitlisted":
                        already_waitlisted.append(schedule_label)
                        print(f"Already on waitlist: {schedule_label}")
                    elif status == "Join Waitlist":
                        new_waitlists.append(schedule_label)
                        waitlist_count += 1
                        click_until_booked_or_waitlisted(status, card)
                        print(f"Joined waitlist for: {schedule_label}")
                    else:
                        new_bookings.append(schedule_label)
                        booking_count += 1
                        click_until_booked_or_waitlisted(status, card)
                        print(f"Successfully booked: {schedule_label}")

def verify_bookings():
    """Check the My Bookings page and print verification results."""
    driver.get("https://appbrewery.github.io/gym/my-bookings/")
    bookings = driver.find_elements(By.CLASS_NAME, "MyBookings_bookingCard__VRdrR")
    routine_days = ["Tue", "Thu"]
    matching_count = 0
    booked_class_names = []

    for b in bookings:
        booking_text = b.find_element(By.TAG_NAME, "p").text
        match_hour = booking_text.split()[4]
        if booking_text[6:9] in routine_days:
            if match_hour == target_time.split()[0]:
                booked_class_names.append(b.find_element(By.TAG_NAME, "h3").text)
                matching_count += 1

    print(f"""\n\n--- BOOKING SUMMARY ---
    New bookings: {booking_count}
    New waitlist entries: {waitlist_count}
    Already booked/waitlisted: {len(bookings)}
    Total Tue/Thu {target_time} classes: {matching_count}\n""")

    print("--- DETAILED CLASS LIST ---")
    def print_class_list(classes, label):
        if classes:
            for c in classes:
                print(f"• [{label}] {c} at {target_time}")

    print_class_list(new_bookings, "New Booking")
    print_class_list(new_waitlists, "New Waitlist")
    print_class_list(already_booked, "Already Booked")
    print_class_list(already_waitlisted, "Already Waitlisted")

    print("\n--- VERIFYING ON MY BOOKINGS PAGE ---")
    for cls in booked_class_names:
        print(f"✓ Verified: {cls}")

    expected_count = len(routine_days)
    print(f"""\n--- VERIFICATION RESULT ---
    Expected: {expected_count} bookings
    Found: {matching_count} bookings""")

    if matching_count >= expected_count:
        print("✅ SUCCESS: All bookings verified!")
    else:
        print(f"❌ MISMATCH: Missing {matching_count-expected_count} bookings")

# Run the process
retry(book_classes, description="Booking classes...")
verify_bookings()

