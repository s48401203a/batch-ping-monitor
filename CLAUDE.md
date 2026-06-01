# CLAUDE.md

保持用中文交流

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Windows批量Ping可视化监控工具 - A real-time network monitoring tool for Windows that visualizes ping statistics for multiple hosts with a modern GUI.

**Tech Stack:**
- Python 3.8+
- PyQt5/PyQt6 for GUI
- pyqtgraph for real-time charts
- scipy + numpy for smooth curve interpolation
- pythonping or ping3 for ICMP operations

## Project Structure

```
ping工具/
├── main.py                 # Application entry point
├── ui/
│   ├── main_window.py     # Main window (controls, layout, signals)
│   ├── themes.py          # Theme definitions and stylesheets
│   └── widgets/
│       ├── chart_widget.py    # Real-time chart with smooth curves
│       └── host_table_widget.py  # Host list table with context menu
├── core/
│   ├── ping_worker.py     # QThread-based ping worker
│   ├── host_manager.py    # Host configuration management
│   ├── data_store.py      # In-memory data storage (deque-based)
│   └── history_manager.py # Persistent history storage (JSON)
├── data/
│   ├── hosts.json         # Saved host configurations
│   └── ping_history.json  # Historical ping data (auto-saved)
├── requirements.txt       # Python dependencies
└── CLAUDE.md             # This documentation
```

## Development Commands

### Initial Setup
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows CMD)
venv\Scripts\activate.bat

# Activate (Windows PowerShell)
venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```bash
python main.py
```

### Code Quality
```bash
# Syntax check
python -m py_compile main.py

# Lint with ruff (if added to dev dependencies)
ruff check .
```

## Architecture Guidelines

### Threading Model
- **UI Thread:** Handle all Qt widget updates via signals/slots
- **Ping Workers:** Use `QThread` per host or thread pool for concurrent pinging
- **Data Update:** Use `QTimer` (1s interval) to refresh UI from shared data structures
- **Thread Safety:** Use `threading.Lock` or Qt signals for cross-thread communication

### Data Flow
1. User adds hosts → `HostManager` stores configuration
2. Start monitoring → Spawn `PingWorker` threads for each host
3. Workers emit signals with ping results → Main thread updates `DataStore`
4. `QTimer` triggers → Read from `DataStore` → Update chart and table widgets
5. Use `collections.deque(maxlen=1000)` per host to auto-limit historical data

### Real-time Chart Implementation
- Use `pyqtgraph.PlotWidget` for performance (handles 20-50 hosts smoothly)
- Create one `PlotDataItem` per host with different colors
- Update strategy: `curve.setData(x_data, y_data)` in timer callback
- Use `curve.setClipToView(True)` for performance (NOT downsampling, which breaks smoothing)
- Enable global antialiasing: `pg.setConfigOptions(antialias=True)`

### Smooth Curve Implementation (Important)

**Problem**: pyqtgraph draws straight lines between data points, resulting in a jagged "line graph" appearance.

**Solution**: Use scipy's `PchipInterpolator` + pre-smoothing convolution

```python
from scipy.interpolate import PchipInterpolator
import numpy as np

def smooth_data(times, latencies):
    n = len(times)
    if n < 3:
        return times, latencies

    t_arr = np.array(times, dtype=np.float64)
    l_arr = np.array(latencies, dtype=np.float64)

    # Remove duplicate timestamps (causes interpolation failure)
    _, unique_idx = np.unique(t_arr, return_index=True)
    unique_idx = np.sort(unique_idx)
    t_arr, l_arr = t_arr[unique_idx], l_arr[unique_idx]

    # Pre-smoothing with Gaussian-like kernel (reduces noise)
    if len(t_arr) > 5:
        kernel = np.array([0.2, 0.6, 0.2])
        l_arr = np.convolve(l_arr, kernel, mode='same')

    # Interpolation multiplier (more points = smoother curve)
    if n > 2000:
        multiplier = 4
    elif n > 500:
        multiplier = 6
    else:
        multiplier = 10

    # Generate smooth curve with PCHIP (no overshoot)
    t_smooth = np.linspace(t_arr[0], t_arr[-1], len(t_arr) * multiplier)
    interpolator = PchipInterpolator(t_arr, l_arr)
    l_smooth = np.maximum(interpolator(t_smooth), 0)

    return t_smooth.tolist(), l_smooth.tolist()
```

**Why PCHIP?**
- `PchipInterpolator` = Piecewise Cubic Hermite Interpolating Polynomial
- **No overshoot**: Unlike cubic spline, PCHIP preserves monotonicity (peak of 200ms won't spike to 30000ms)
- Smooth C1 continuous curves (continuous first derivative)

**Why NOT these alternatives?**
- `scipy.interpolate.make_interp_spline`: Can cause extreme overshoot on noisy data
- `scipy.interpolate.interp1d(kind='cubic')`: Similar overshoot issues
- Moving average only: Smooths values but still results in line graph
- Catmull-Rom spline: Works but can be undone by pyqtgraph's downsampling

**Critical**: Do NOT use `setDownsampling()` - it removes interpolated points and breaks smoothing. Use `setClipToView(True)` instead for performance.

### UI State Management
- Status colors:
  - Green: latency < 100ms
  - Yellow: 100-300ms
  - Red: timeout or packet loss
- Use Qt stylesheets (QSS) for consistent dark theme
- Disable/enable controls based on monitoring state (running/stopped)

## Windows Encoding Rules

**Critical:** All UI strings and configuration files must handle Chinese characters correctly.

### Python Files
- Always use UTF-8 encoding: `# -*- coding: utf-8 -*-` at top
- For file I/O with Chinese: `open(file, 'r', encoding='utf-8')`
- Console output: May need `sys.stdout.reconfigure(encoding='utf-8')` in some environments

### Batch Scripts (if created)
- **Recommended:** Save as GBK encoding
- **Alternative:** UTF-8 without BOM + add `chcp 65001 >nul` as second line
- Never use UTF-8 with BOM

## Key Implementation Notes

### Ping Implementation
- Use `pythonping` or `ping3` library (avoid subprocess calls for performance)
- Handle exceptions: network unreachable, host unreachable, timeout
- Parse TTL and packet size from responses
- Calculate statistics: min/max/avg latency, packet loss %

### Performance Requirements
- Support 20-50 concurrent hosts
- Chart refresh ≥1 FPS
- Non-blocking UI (all ping operations in background threads)
- Memory: Limit history to 1000 points per host (configurable)

### Configuration Persistence
- Save host list and settings to JSON/INI file
- Auto-load on startup
- Support import/export from CSV/TXT

### Error Handling
- Graceful degradation if host unreachable
- Show user-friendly error messages in status bar
- Log errors to console for debugging

## Testing Strategy

### Manual Testing Checklist
1. Add hosts (IP and domain names)
2. Start monitoring → verify all hosts ping concurrently
3. Stop/pause → verify threads cleanup properly
4. Chart updates smoothly without lag
5. Status colors reflect actual latency correctly
6. Import/export host lists
7. Test with unreachable hosts (timeout handling)
8. Chinese characters display correctly in all UI elements

### Performance Testing
- Monitor 50 hosts simultaneously for 10 minutes
- Check memory usage stays stable (no leaks)
- Verify UI remains responsive

## Common Development Pitfalls

1. **UI Freezing:** Never call blocking ping operations in main thread
2. **Thread Safety:** Always use signals to update UI from worker threads, never direct widget access
3. **Memory Leaks:** Ensure worker threads are properly stopped and cleaned up
4. **Chart Performance:** Use `setClipToView(True)` instead of `setDownsampling()` when using smooth curves
5. **Chinese Display:** Test on Windows with Chinese locale, verify no garbled text
6. **Smooth Curve Overshoot:** Never use `make_interp_spline` or cubic spline on noisy ping data - use `PchipInterpolator`
7. **Duplicate Timestamps:** Always deduplicate time arrays before interpolation (causes scipy to fail)
8. **Python Cache:** After modifying .py files, clear `__pycache__` folders or restart the application to ensure changes take effect

## Dependencies (requirements.txt)

```
PyQt5>=5.15.0  # or PyQt6>=6.0.0
pyqtgraph>=0.13.0
pythonping>=1.1.0  # or ping3>=4.0.0
scipy>=1.7.0  # Required for smooth curves (PchipInterpolator)
numpy>=1.20.0  # Required for array operations
```

Optional dependencies:
```
openpyxl>=3.0.0  # For Excel export
```

## UI Layout Solutions

### Scrollable Legend Panel
When monitoring many hosts, legend buttons may overflow. Solution:

```python
from PyQt5.QtWidgets import QScrollArea

# Create scroll area for legend buttons
scroll_area = QScrollArea()
scroll_area.setWidgetResizable(True)
scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")

# Add buttons to inner widget, then set as scroll area content
buttons_widget = QWidget()
buttons_layout = QHBoxLayout(buttons_widget)
buttons_layout.addStretch()  # Keep buttons left-aligned
scroll_area.setWidget(buttons_widget)

# Insert new buttons before the stretch
count = buttons_layout.count()
buttons_layout.insertWidget(count - 1, new_button)
```

### Right-Click Context Menu for Table
Allow users to delete individual hosts via right-click:

```python
# In table widget __init__
self.setContextMenuPolicy(Qt.CustomContextMenu)
self.customContextMenuRequested.connect(self.show_context_menu)

# Signal for delete request
host_delete_requested = pyqtSignal(str)

def show_context_menu(self, position):
    row = self.rowAt(position.y())
    if row < 0:
        return
    host = self.item(row, 1).text()

    menu = QMenu(self)
    delete_action = QAction('删除此主机', self)
    delete_action.triggered.connect(lambda: self.host_delete_requested.emit(host))
    menu.addAction(delete_action)
    menu.exec_(QCursor.pos())
```

### Input Field Auto-Submit
Enable Enter key to add host and start monitoring:

```python
self.host_input.returnPressed.connect(self.add_host_and_start)

def add_host_and_start(self):
    self.add_host()
    if not self.is_monitoring:
        self.start_monitoring()
```
