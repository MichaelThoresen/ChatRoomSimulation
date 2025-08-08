import curses
import time
import random
import os
import json
from datetime import datetime

# === Loaders ===

def load_users(path="users.txt"):
    with open(path, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def load_messages(path="messages.json"):
    with open(path, 'r') as f:
        data = json.load(f)
    return data['general'], data['replies']

def load_threads(path="threaded_conversations.json"):
    with open(path, 'r') as f:
        return json.load(f)

def load_personalities(path="personalities.json"):
    with open(path, 'r') as f:
        return json.load(f)

def load_banter(path="banter_events.json"):
    with open(path, 'r') as f:
        return json.load(f)

# === Utilities ===

def get_log_filename(log_dir="logs"):
    os.makedirs(log_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(log_dir, f"chat_log_{timestamp}.json")

def log_message(log_file, entry, first=False, last=False):
    with open(log_file, 'a') as f:
        if first:
            f.write('[\n')
        json.dump(entry, f)
        f.write(',\n' if not last else '\n]')

# === Personalization ===

def personalize_message(user, message, personalities):
    profile = personalities.get(user, {})
    prefix = random.choice(profile.get("prefixes", [])) + " " if profile.get("prefixes") else ""
    emote = " " + random.choice(profile.get("emotes", [])) if profile.get("emotes") else ""
    return f"{prefix}{message}{emote}"

# === UI Simulation ===

def simulate_ui(stdscr, users, general_msgs, reply_msgs, threads, personalities, banter, log_file):
    # Setup curses and colors
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    # Color pairs: (fg, bg)
    curses.init_pair(1, curses.COLOR_YELLOW, -1)   # System messages
    curses.init_pair(2, curses.COLOR_CYAN, -1)     # Thread messages
    curses.init_pair(3, curses.COLOR_MAGENTA, -1)  # Typing indicator
    curses.init_pair(4, curses.COLOR_GREEN, -1)    # User messages
    curses.init_pair(5, curses.COLOR_WHITE, curses.COLOR_BLUE)  # Sidebar header

    stdscr.nodelay(True)
    stdscr.timeout(100)

    height, width = stdscr.getmaxyx()
    chat_width = width - 25
    chat_win = curses.newwin(height-1, chat_width, 0, 0)
    side_win = curses.newwin(height-1, 25, 0, chat_width)
    footer_win = curses.newwin(1, width, height-1, 0)

    # Initialize log
    log_message(log_file, {}, first=True)

    # Initial system messages
    chat_log = []
    init_msgs = [
        ("SYSTEM", "[*] Connecting to darknet node @ 127.0.0.1:31337..."),
        ("SYSTEM", "[+] Handshake accepted."),
        ("SYSTEM", "[+] Welcome back, agent.")
    ]
    for u, m in init_msgs:
        chat_log.append((u, m))
        log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": u, "message": m, "type": "system"})
        time.sleep(0.5)

    # Initial state
    connected_users = random.sample(users, 10)
    message_counter = 0
    next_thread = random.randint(80, 120)
    next_user_event = random.randint(15, 60)
    next_banter = random.randint(40, 100)
    in_burst = False
    in_lull = False
    next_burst = random.randint(50, 150)
    burst_end = 0
    lull_end = 0

    while True:
        # Easter egg: lonely echo when only one user remains
        if len(connected_users) == 1:
            lone = connected_users[0]
            egg_msg = f"Echo... is anybody there, {lone}?"
            chat_log.append(("SYSTEM", egg_msg))
            log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": "SYSTEM", "message": egg_msg, "type": "easter_egg"})
            time.sleep(1)

        # Join/leave events
        if message_counter >= next_user_event:
            if len(connected_users) < len(users) and random.random() < 0.6:
                new_user = random.choice([u for u in users if u not in connected_users])
                connected_users.append(new_user)
                sys_msg = f"{new_user} has joined the node. ({len(connected_users)} users connected)"
                chat_log.append(("SYSTEM", sys_msg))
                log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": "SYSTEM", "message": sys_msg, "type": "system"})
                if banter and random.random() < 0.5:
                    for entry in random.choice(banter):
                        chat_log.append((entry["user"], entry["message"]))
                        log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": entry["user"], "message": entry["message"], "type": "banter"})
                        time.sleep(0.3)
            elif len(connected_users) > 3 and random.random() < 0.5:
                leaving_user = random.choice(connected_users)
                net_error = random.random() < 0.2
                if net_error:
                    sys_msg = f"{leaving_user} dropped due to network instability."
                    chat_log.append(("SYSTEM", sys_msg))
                    log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": "SYSTEM", "message": sys_msg, "type": "system"})
                    connected_users.remove(leaving_user)
                    other = random.choice(connected_users)
                    callout = random.choice([
                        f"yo where'd {leaving_user} go?",
                        f"{leaving_user} got packet smacked again lmao",
                        f"another tor hiccup for {leaving_user}?",
                        f"{leaving_user}'s rig must've crashed.",
                        f"bruh {leaving_user} unplugged the router again?"
                    ])
                    chat_log.append((other, callout))
                    log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": other, "message": callout, "type": "callout"})
                else:
                    connected_users.remove(leaving_user)
                    sys_msg = f"{leaving_user} has disconnected. ({len(connected_users)} users connected)"
                    chat_log.append(("SYSTEM", sys_msg))
                    log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": "SYSTEM", "message": sys_msg, "type": "system"})
            next_user_event = message_counter + random.randint(15, 60)

        # Banter events
        if message_counter == next_banter and banter:
            for entry in random.choice(banter):
                chat_log.append((entry["user"], entry["message"]))
                log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": entry["user"], "message": entry["message"], "type": "banter"})
                time.sleep(0.3)
            next_banter = message_counter + random.randint(40, 100)

        # Thread events
        if message_counter >= next_thread and threads:
            sys_msg = f"[!] Coordinated thread detected..."
            chat_log.append(("SYSTEM", sys_msg))
            log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": "SYSTEM", "message": sys_msg, "type": "thread_start"})
            for entry in random.choice(threads):
                thread_msg = f"[THREAD] {entry['message']}"
                chat_log.append((entry['user'], thread_msg))
                log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": entry['user'], "message": thread_msg, "type": "thread"})
                time.sleep(0.3)
            sys_msg_end = "[!] Thread concluded."
            chat_log.append(("SYSTEM", sys_msg_end))
            log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": "SYSTEM", "message": sys_msg_end, "type": "thread_end"})
            message_counter += 1
            next_thread = message_counter + random.randint(80, 120)
            continue

        # Burst/Lull scheduling
        if message_counter >= next_burst and not in_burst and not in_lull:
            if random.random() < 0.5:
                in_burst = True
                burst_end = message_counter + random.randint(5, 15)
            else:
                in_lull = True
                lull_end = message_counter + random.randint(5, 15)
            next_burst = message_counter + random.randint(50, 150)

        # Message selection and typing indicator
        sender = random.choice(connected_users)
        profile = personalities.get(sender, {})
        eligible = [m for m in chat_log if m[0] != sender and not m[0].startswith("SYSTEM")]
        if random.random() < (0.5 if profile.get("prefers_reply") else 0.2) and eligible:
            target_user = random.choice(eligible)[0]
            raw_msg = random.choice(reply_msgs).format(user=target_user)
            mtype = "reply"
        else:
            raw_msg = random.choice(general_msgs)
            mtype = "general"
        personalized = personalize_message(sender, raw_msg, personalities)

        typing_text = f"{sender} is typing..."
        chat_log.append(("SYSTEM", typing_text))
        log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": "SYSTEM", "message": typing_text, "type": "typing"})

        # Rendering typing indicator only (similar redraw as before)
        chat_win.erase(); side_win.erase()
        chat_win.border(0); side_win.border(0)
        chat_win.addstr(0, 2, " CHAT ROOM ", curses.A_BOLD | curses.A_UNDERLINE)
        side_win.addstr(0, 2, " USERS ", curses.color_pair(5) | curses.A_BOLD)
        max_lines = height-3
        for idx, (u, ms) in enumerate(chat_log[-max_lines:]):
            y = idx + 1
            if u == "SYSTEM" and ms == typing_text:
                    chat_win.attron(curses.color_pair(3)); chat_win.addstr(y, 2, ms); chat_win.attroff(curses.color_pair(3))
            elif u == "SYSTEM":
                    chat_win.attron(curses.color_pair(1)|curses.A_BOLD); chat_win.addstr(y, 2, ms); chat_win.attroff(curses.color_pair(1)|curses.A_BOLD)
            elif ms.startswith("[THREAD]"):
                chat_win.attron(curses.color_pair(2)); chat_win.addstr(y, 2, f"<{u}> {ms}"); chat_win.attroff(curses.color_pair(2))
            else:
                chat_win.attron(curses.color_pair(4)); chat_win.addstr(y, 2, f"<{u}> {ms}"); chat_win.attroff(curses.color_pair(4))
        for i, usr in enumerate(connected_users[:height-3]): side_win.addstr(i+1, 2, f"• {usr}")
        chat_win.noutrefresh(); side_win.noutrefresh(); footer_win.noutrefresh(); curses.doupdate()
        time.sleep(random.uniform(0.5,1.0))
        if chat_log and chat_log[-1][1] == typing_text: chat_log.pop()

        # Append and render actual message
        chat_log.append((sender, personalized))
        log_message(log_file, {"timestamp": time.strftime("[%H:%M:%S]"), "user": sender, "message": personalized, "type": mtype})
        chat_win.erase(); side_win.erase()
        chat_win.border(0); side_win.border(0)
        chat_win.addstr(0, 2, " CHAT ROOM ", curses.A_BOLD | curses.A_UNDERLINE)
        side_win.addstr(0, 2, " USERS ", curses.color_pair(5) | curses.A_BOLD)
        for idx, (u, ms) in enumerate(chat_log[-max_lines:]):
            y = idx + 1
            if u == "SYSTEM":
                chat_win.attron(curses.color_pair(1)|curses.A_BOLD); chat_win.addstr(y, 2, ms); chat_win.attroff(curses.color_pair(1)|curses.A_BOLD)
            elif ms.startswith("[THREAD]"):
                chat_win.attron(curses.color_pair(2)); chat_win.addstr(y, 2, f"<{u}> {ms}"); chat_win.attroff(curses.color_pair(2))
            else:
                chat_win.attron(curses.color_pair(4)); chat_win.addstr(y, 2, f"<{u}> {ms}"); chat_win.attroff(curses.color_pair(4))
        for i, usr in enumerate(connected_users[:height-3]): side_win.addstr(i+1, 2, f"• {usr}")
        chat_win.noutrefresh(); side_win.noutrefresh(); footer_win.noutrefresh(); curses.doupdate()

        # Determine pace
        speed = 0.05 + random.uniform(0.01,1.0)
        base = min(6, len(personalized)*speed)
        if in_burst and message_counter < burst_end: sleep = random.uniform(0.1,0.3)
        elif in_lull and message_counter < lull_end: sleep = random.uniform(base*2, base*3)
        else: sleep = random.uniform(base*0.5, base*1.2); in_burst = in_lull = False
        time.sleep(sleep)

        message_counter += 1
        # Redraw chat and sidebar
        chat_win.erase(); side_win.erase()
        chat_win.border(0)
        side_win.border(0)

        # Titles
        chat_win.addstr(0, 2, " CHAT ROOM ", curses.A_BOLD | curses.A_UNDERLINE)
        side_win.addstr(0, 2, " USERS ", curses.color_pair(5) | curses.A_BOLD)

        # Display messages
        max_lines = height-3
        for idx, (u, ms) in enumerate(chat_log[-max_lines:]):
            y = idx + 1
            if u == "SYSTEM":
                chat_win.attron(curses.color_pair(1) | curses.A_BOLD)
                chat_win.addstr(y, 2, ms)
                chat_win.attroff(curses.color_pair(1) | curses.A_BOLD)
            elif ms.startswith("[THREAD]"):
                chat_win.attron(curses.color_pair(2))
                chat_win.addstr(y, 2, f"<{u}> {ms}")
                chat_win.attroff(curses.color_pair(2))
            else:
                chat_win.attron(curses.color_pair(4))
                chat_win.addstr(y, 2, f"<{u}> {ms}")
                chat_win.attroff(curses.color_pair(4))

        # Display connected users
        for i, usr in enumerate(connected_users[:height-3]):
            side_win.addstr(i+1, 2, f"• {usr}")

        # Footer
        footer_win.erase()
        footer_win.bkgd(' ', curses.A_REVERSE)
        footer_win.addstr(0, 2, f"Messages: {message_counter}  Mode: {'BURST' if in_burst else 'LULL' if in_lull else 'NORMAL'} | Press 'q' to quit")

        # Refresh all
        chat_win.noutrefresh(); side_win.noutrefresh(); footer_win.noutrefresh()
        curses.doupdate()

        # Delay and increment
        time.sleep(random.uniform(0.1, 0.3) if in_burst else random.uniform(0.5,1.5))
        message_counter += 1

if __name__ == "__main__":
    users = load_users(); general, reply = load_messages(); threads = load_threads(); personalities = load_personalities(); banter = load_banter()
    log_file = get_log_filename(); curses.wrapper(simulate_ui, users, general, reply, threads, personalities, banter, log_file)
    users = load_users()
    general, reply = load_messages()
    threads = load_threads()
    personalities = load_personalities()
    banter = load_banter()
    log_file = get_log_filename()
    curses.wrapper(simulate_ui, users, general, reply, threads, personalities, banter, log_file)

