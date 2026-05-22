#!/usr/bin/env python3
"""
Beautiful Terminal Clock with Matrix Effects
Linux Manjaro GNOME compatible
"""

import time
import sys
import os
from datetime import datetime
import random

# ANSI Color codes for matrix green effect
class Colors:
    RESET = '\033[0m'
    DARK_GREEN = '\033[38;5;22m'      # Very dark green
    GREEN1 = '\033[38;5;28m'          # Dark green
    GREEN2 = '\033[38;5;34m'          # Medium green
    GREEN3 = '\033[38;5;40m'          # Bright green
    GREEN4 = '\033[38;5;46m'          # Very bright green
    BOLD = '\033[1m'
    DIM = '\033[2m'
    BRIGHT = '\033[1m'
    CLEAR = '\033[2J'
    HIDE_CURSOR = '\033[?25l'
    SHOW_CURSOR = '\033[?25h'

# Unicode digital display segments
UNICODE_DIGITS = {
    '0': '█████\n█   █\n█   █\n█   █\n█████',
    '1': '    █\n    █\n    █\n    █\n    █',
    '2': '█████\n    █\n█████\n█    \n█████',
    '3': '█████\n    █\n█████\n    █\n█████',
    '4': '█   █\n█   █\n█████\n    █\n    █',
    '5': '█████\n█    \n█████\n    █\n█████',
    '6': '█████\n█    \n█████\n█   █\n█████',
    '7': '█████\n    █\n    █\n    █\n    █',
    '8': '█████\n█   █\n█████\n█   █\n█████',
    '9': '█████\n█   █\n█████\n    █\n█████',
    ':': '  \n █ \n   \n █ \n  ',
}

class MatrixRain:
    """Matrix rain effect for background"""
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.columns = [{'pos': random.randint(0, height), 'speed': random.uniform(0.5, 2)} 
                       for _ in range(width // 2)]
    
    def get_line(self, line_num):
        """Get matrix rain for a specific line"""
        line = ''
        for col in range(self.width):
            if random.random() > 0.95:
                color = random.choice([Colors.DARK_GREEN, Colors.GREEN1, Colors.GREEN2])
                line += color + random.choice(['█', '▓', '▒', '░', '0', '1']) + Colors.RESET
            else:
                line += ' '
        return line

class ClockRenderer:
    """Renders the clock with effects"""
    def __init__(self):
        self.pulse_intensity = 0
        self.pulse_direction = 1
        self.glow_chars = ['░', '▒', '▓', '█']
        self.glow_index = 0
        self.separator_angle = 0
        self.matrix_rain = None
    
    def get_color_by_intensity(self, intensity):
        """Get color based on pulse intensity (0-1)"""
        colors = [Colors.DARK_GREEN, Colors.GREEN1, Colors.GREEN2, Colors.GREEN3, Colors.GREEN4]
        index = int(intensity * (len(colors) - 1))
        return colors[index]
    
    def update_pulse(self):
        """Update pulse animation"""
        self.pulse_intensity += self.pulse_direction * 0.05
        if self.pulse_intensity >= 1:
            self.pulse_direction = -1
        elif self.pulse_intensity <= 0:
            self.pulse_direction = 1
    
    def render_digit(self, digit, glow=False):
        """Render a single digit with glow effect"""
        digit_lines = UNICODE_DIGITS[digit].split('\n')
        color = self.get_color_by_intensity(self.pulse_intensity)
        
        result = []
        for line in digit_lines:
            if glow:
                glowing_line = ''
                for char in line:
                    if char == '█':
                        glowing_line += color + self.glow_chars[self.glow_index] + Colors.RESET
                    else:
                        glowing_line += char
                result.append(glowing_line)
            else:
                result.append(color + line + Colors.RESET)
        
        return result
    
    def render_separator(self):
        """Render pulsing time separator"""
        colors = [Colors.DARK_GREEN, Colors.GREEN2, Colors.GREEN4, Colors.GREEN2]
        color = colors[int(self.pulse_intensity * 3)]
        
        lines = [
            color + '   ' + Colors.RESET,
            color + ' █ ' + Colors.RESET,
            color + '   ' + Colors.RESET,
            color + ' █ ' + Colors.RESET,
            color + '   ' + Colors.RESET,
        ]
        return lines
    
    def render_clock(self, hours, minutes, seconds, day_of_week, date_str):
        """Render complete clock display"""
        self.update_pulse()
        self.glow_index = (self.glow_index + 1) % len(self.glow_chars)
        
        # Get digit renderers
        h1 = self.render_digit(hours[0], glow=True)
        h2 = self.render_digit(hours[1], glow=True)
        sep1 = self.render_separator()
        m1 = self.render_digit(minutes[0], glow=True)
        m2 = self.render_digit(minutes[1], glow=True)
        sep2 = self.render_separator()
        s1 = self.render_digit(seconds[0], glow=False)
        s2 = self.render_digit(seconds[1], glow=False)
        
        # Combine lines
        output = []
        for i in range(5):
            line = h1[i] + '  ' + h2[i] + sep1[i] + m1[i] + '  ' + m2[i] + sep2[i] + s1[i] + '  ' + s2[i]
            output.append(line)
        
        # Add decorative line
        dec_color = self.get_color_by_intensity(self.pulse_intensity)
        decorator = dec_color + '═' * 50 + Colors.RESET
        output.append('')
        output.append(decorator)
        
        # Add date and day
        date_color = Colors.GREEN2
        date_line = f"{date_color}{day_of_week}  {date_str}{Colors.RESET}"
        output.append(date_line)
        
        return '\n'.join(output)

def get_terminal_size():
    """Get terminal dimensions"""
    try:
        return os.get_terminal_size()
    except:
        return os.terminal_size((80, 24))

def main():
    """Main clock loop"""
    try:
        # Setup
        sys.stdout.write(Colors.HIDE_CURSOR)
        sys.stdout.flush()
        
        renderer = ClockRenderer()
        
        # Days of week
        days = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота', 'Воскресенье']
        
        print(Colors.CLEAR, end='')
        
        # Main loop
        while True:
            now = datetime.now()
            hours = f"{now.hour:02d}"
            minutes = f"{now.minute:02d}"
            seconds = f"{now.second:02d}"
            
            day_of_week = days[now.weekday()]
            date_str = now.strftime("%d.%m.%Y")
            
            # Render clock
            clock_display = renderer.render_clock(hours, minutes, seconds, day_of_week, date_str)
            
            # Center on screen
            terminal_size = get_terminal_size()
            lines = clock_display.split('\n')
            
            # Calculate padding
            padding_top = (terminal_size.lines - len(lines)) // 2
            padding_left = (terminal_size.columns - 50) // 2
            
            # Clear screen and print
            sys.stdout.write(Colors.CLEAR)
            sys.stdout.write(f"\033[{padding_top}H")  # Move cursor to vertical position
            
            for line in lines:
                sys.stdout.write(f"\033[{padding_left}G")  # Move cursor to horizontal position
                sys.stdout.write(line + '\n')
            
            sys.stdout.flush()
            
            # Update rate (smooth animation)
            time.sleep(0.05)
    
    except KeyboardInterrupt:
        print(f"\n{Colors.RESET}")
        sys.stdout.write(Colors.SHOW_CURSOR)
        sys.stdout.flush()
        sys.exit(0)

if __name__ == '__main__':
    main()
