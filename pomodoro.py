import tkinter as tk
# standard Python interface to the GUI(Graphical User Interface) toolkit
# You can make windows, dialogs, buttons, menus, text boxes, etc.
from tkinter import messagebox
# submodule of tkinter for message boxes(pop up dialogs) 
import platform
# to check the operating system(Windows or not)

# --- Timer setting ---
WORK_MIN = 25
BREAK_MIN = 5
LONG_BREAK_MIN = 15
LONG_AFTER = 4

# --- sound setting ---
# platform.system() returns the name of the OS(windows)
# if it's windows, we try to import winsound module and try to make a sound
# if not, no sound(so no error?)
USE_WINSOUND = platform.system() == "Windows"
if USE_WINSOUND:
    try:
        import winsound
    except Exception:
        USE_WINSOUND = False

# the class Minipomodoro inherits from tk.Tk(the main window class in tkinter)
class MiniPomodoro(tk.Tk):
    def __init__(self):
        super().__init__() # super() calls the parent class(tk.Tk) constructor -> creates the main window
        self.title("Mini Pomodoro") # set the title of the window
        self.resizable(False, False) # make the window not resizable

        # --- first states (when it's opened?) ---
        self.mode = "Work"    # just a string to indicate the current mode -> "Work"
        self.pomos_done = 0 # number of pomodoros completed
        self.in_long = False # whether currently in a long break -> NO
        self.total_secs = WORK_MIN * 60 # total seconds for the current mode
        self.remaining = self.total_secs # remaining seconds in the current mode
        self.running = False # whether the timer is running -> NO
        self.after_id = None # id for the after() method, used to cancel the timer
        
        # --- UI setup ---
        # the main label showing the time
        self.time_lbl = tk.Label(self, text=self._fmt(self.remaining), font=("segoe UI", 36, "bold")) 
        # self._fmt is a method defined below to format seconds into MM:SS
        # pack() is a geometry manager to place the widget in the window
        self.time_lbl.pack(padx=12, pady=(12, 4)) # padx: horizontal padding, pady: vertical padding(top, bottom)

        # the info label showing the mode and pomodoros done         
        self.info_lbl = tk.Label(self, text="Ready - 25/5 default - space+start/pause") # initial text
        self.info_lbl.pack(padx=12, pady=(0, 8)) 
        
        # the frame to hold the buttons
        btns = tk.Frame(self) # Frame is a container widget to hold other widgets
        btns.pack(pady=(0, 12)) 

        # three buttons: Start/Pause, Reset, Skip
        self.start_btn = tk.Button(btns, text="Start", width=10, command=self.toggle) 
        self.reset_btn = tk.Button(btns, text="Reset", width=10, command=self.reset_timer)
        self.skip_btn = tk.Button(btns, text="Skip", width=10, command=self.skip)
        # grid() is another geometry manager to place widgets in a grid layout (not pack this time!)
        self.start_btn.grid(row=0, column=0, padx=4)
        self.reset_btn.grid(row=0, column=1, padx=4)
        self.skip_btn.grid(row=0, column=2, padx=4)
        
        # --- key bindings ---
        self.bind("<space>", lambda event: self.toggle()) 
        self.bind("<Key-s>", lambda event: self.skip())
        self.bind("<Key-r>", lambda event: self.reset_timer())
        
        # --- initial mode (when it's opened?) ---
        self._apply_mode("Work") # set the initial mode to "Work"
        
    # --- core ---
    def _fmt(self, s): # format seconds into MM:SS
        s = max(0, int(s))
        return f"{s//60:02d}:{s%60:02}" 
    
    # set the mode to "Work" or "Break" and update the timer accordingly
    def _apply_mode(self, mode):
        self.mode = mode # set the current mode
        if mode == "Work":
            mins = WORK_MIN
            self.in_long = False # not in long break
            
        else:
            # short or long
            if self.pomos_done and self.pomos_done % LONG_AFTER == 0: 
                mins = LONG_BREAK_MIN
                self.in_long = True
            else: 
                mins = BREAK_MIN
                self.in_long = False 
        self.total_secs = mins * 60 
        self.remaining = self.total_secs # reset remaining time
        self.running = False # stop the timer
        self._paint() # update the UI

    # update the UI elements based on the current state    
    def _paint(self):
        self.time_lbl.config(text=self._fmt(self.remaining)) # remaining time
        sub = "work" if self.mode == "Work" else ("Long break" if self.in_long else "break") # sub text for info label
        self.info_lbl.config(text=f"{sub} - Pomodoros today: {self.pomos_done}") # number of completed pomodoros
        self.start_btn.config(text="Pause" if self.running else "Start") # update the start button text
        self.title(f"{'Mini Pomodoro' if self.mode=='Work' else 'pause'} {self._fmt(self.remaining)} -- Pomodoro") # update the window title

    # timer 
    def _tick(self): 
        if not self.running: # if not running, do nothing
            return
        if self.remaining > 0: # if there is remaining time, decrease it by 1 second
            self.remaining -= 1
            self._paint() # update the UI
            self.after_id = self.after(1000, self._tick) # call _tick again after 1000 ms(1 second)
        else: # time's up
            self._ding() # play sound and show message box
            self._complete_phase() # complete the current phase and switch mode
    
    # sound and message box 
    def _ding(self): 
        if USE_WINSOUND: 
            try: winsound.MessageBeep(winsound.MB_ICONASTERISK) # play a sound with winsound if on Windows
            except Exception: pass # ignore any errors
        else:
            try: self.bell() # on non-Windows(for Mac, Linux), use the bell() method to make a sound
            except Exception: pass # ignore any errors
        try:
            title = "Time for a break! " if self.mode == "Work" else "Time to work!" # title for the message box
            messagebox.showinfo(title, "Next session starting") # show an info message box
        except Exception: # ignore any errors
            pass

    # complete the current phase and switch mode    
    def _complete_phase(self):
        self.running = False # stop the timer
        if self.after_id: # if there is a scheduled after() call, cancel it
            self.after_cancel(self.after_id) # cancel the scheduled call
            self.after_id = None # reset after_id
            
        if self.mode == "Work": 
            self.pomos_done += 1 # increment the number of completed pomodoros
            self._apply_mode("Break") # switch to "Break" mode
        else:
            self._apply_mode("Work") # switch to "Work" mode
        # auto_start to keep it simple
        self.start() # start the timer automatically for the next phase
        
    # --- actions ---
    # start the timer
    def start(self):
        if self.running: return # if already running, do nothing
        self.running = True 
        self._paint() 
        self.after_id = self.after(1000, self._tick) # call _tick after 1000 ms(1 second)
        
    # pause the timer
    def pause(self):
        self.running = False 
        if self.after_id: # if there is a scheduled after() call, cancel it
            self.after_cancel(self.after_id) # cancel the scheduled call(_tick())
            self.after_id = None # reset after_id
        self._paint()

    # toggle between start and pause
    def toggle(self):
        if self.running:
            self.pause() # pause
        else:
            self.start() # start

    # reset the timer to the initial time of the current mode    
    def reset_timer(self):
        self.pause() # pause the timer
        self.remaining = self.total_secs # reset remaining time
        self._paint() # update the UI

    # skip the current phase and switch to the next        
    def skip(self):
        self._complete_phase() # complete the current phase and switch mode

# --- main ---
if __name__ == "__main__": # if this script is run directly
    app = MiniPomodoro() # create an instance of MiniPomodoro
    app.mainloop() # start the main event loop to run the application

