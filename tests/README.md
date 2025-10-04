# Test Suite Documentation

This directory contains the refactored Playwright test suite for the feedback-backend application, designed to work with the new dynamic API-based architecture.

## 📁 Directory Structure

```
tests/
├── README.md                 # This documentation
├── conftest.py              # Global test fixtures and backend startup
├── test_base.py             # Base test class with common utilities
├── pytest.ini              # Pytest configuration
├── unit/                    # Unit tests with mocked APIs
│   ├── __init__.py
│   └── test_dashboard_mocked.py
├── integration/             # Integration tests with live backend
│   ├── __init__.py
│   ├── test_dashboard.py    # Main dashboard tests (refactored)
│   ├── test_cluster_analysis.py
│   ├── test_cluster_interactions.py
│   ├── test_cluster_trendline.py
│   ├── test_comprehensive.py
│   └── test_tooltips.py
└── utils/                   # Test utilities and helpers
    ├── __init__.py
    └── test_helpers.py      # Reusable test utilities
```

## 🚀 Quick Start

### Installation

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Install Playwright browsers:**
   ```bash
   playwright install
   ```

### Running Tests

```bash
# Run all tests
npm test

# Run integration tests only (requires backend)
npm run test:integration

# Run unit tests only (mocked APIs)
npm run test:unit

# Run tests with browser visible (for debugging)
npm run test:headed

# Run specific test file
python -m pytest tests/integration/test_dashboard.py -v

# Run specific test method
python -m pytest tests/integration/test_dashboard.py::TestDashboard::test_dashboard_loads_and_displays_data -v
```

## 🔧 Key Features

### 1. Automatic Backend Management
The `conftest.py` automatically starts and stops the backend server for integration tests:
- ✅ Detects if backend is already running
- ✅ Starts backend if needed
- ✅ Waits for backend to be ready
- ✅ Cleans up after tests complete

### 2. Robust Wait Strategies
The `BasePlaywrightTest` class provides comprehensive waiting:
- ✅ Waits for API responses to complete
- ✅ Waits for DOM elements to render
- ✅ Waits for network to be idle
- ✅ Validates minimum data is loaded

### 3. Flexible Data Validation
Tests work with dynamic data instead of hardcoded values:
- ✅ Validates data patterns rather than exact values
- ✅ Checks structure and ranges instead of specific counts
- ✅ Adapts to different data volumes

### 4. Multiple Testing Strategies

#### Integration Tests (`tests/integration/`)
- Use live backend and real API calls
- Test complete end-to-end functionality
- Slower but more realistic

#### Unit Tests (`tests/unit/`)
- Use mocked API responses
- Test specific component behavior
- Faster and more predictable

## 📋 Test Categories

### Dashboard Tests (`test_dashboard.py`)

#### Integration Tests:
- `test_dashboard_loads_and_displays_data()` - Basic loading and data display
- `test_error_analysis_rates_display()` - Error rate calculations
- `test_charts_are_rendered()` - Chart rendering validation
- `test_client_filter_functionality()` - Filter behavior
- `test_dashboard_data_structure_integrity()` - API/UI data consistency
- `test_dashboard_performance_and_responsiveness()` - Performance benchmarks
- `test_error_handling_and_console_logs()` - Error detection

#### Unit Tests (Mocked):
- `test_dashboard_with_known_data()` - Controlled data testing
- `test_client_filter_with_mocked_data()` - Filter logic testing
- `test_error_rate_calculations_with_known_errors()` - Error calculation validation
- `test_empty_data_handling()` - Edge case handling

## 🛠️ Writing New Tests

### 1. Inheriting from BasePlaywrightTest

```python
from test_base import BasePlaywrightTest

class TestNewFeature(BasePlaywrightTest):
    @pytest.mark.integration
    async def test_new_feature(self, browser_setup):
        page = browser_setup
        await self.wait_for_app_ready(page)
        # Your test code here
```

### 2. Using Test Utilities

```python
from tests.utils.test_helpers import TestDataGenerator, DashboardAssertions

# Generate mock data
mock_data = TestDataGenerator.create_multi_client_dataset(
    clients=["DXC", "IBMGN"],
    records_per_client=10
)

# Use common assertions
await DashboardAssertions.assert_error_rate_is_percentage(page, "falsePositiveRate")
```

### 3. Mocking API Responses

```python
# Mock API response for unit tests
await self.mock_api_response(page, "/api/feedback", mock_data)
```

## 🐛 Debugging Failed Tests

### 1. Run with Visible Browser
```bash
npm run test:headed
```

### 2. Debug Specific Test
```bash
python -m pytest tests/integration/test_dashboard.py::TestDashboard::test_specific_test -v -s --headed
```

### 3. Capture Debug Information
The base test class automatically captures screenshots and HTML on failures:
- Screenshots: `debug_<timestamp>.png`
- HTML content: `debug_<timestamp>.html`

### 4. Check Console Logs
Tests automatically capture and display console messages for debugging.

## 📊 Test Markers

Use pytest markers to categorize tests:

```python
@pytest.mark.integration  # Requires running backend
@pytest.mark.unit         # Standalone with mocked data
@pytest.mark.slow         # Long-running tests
@pytest.mark.smoke        # Quick smoke tests
```

Run specific markers:
```bash
# Run only integration tests
python -m pytest -m integration

# Run only unit tests
python -m pytest -m unit

# Run smoke tests only
python -m pytest -m smoke
```

## 🔄 Migrating Old Tests

To migrate existing tests to the new framework:

1. **Change the test structure:**
   ```python
   # Old
   async def test_something():
       async with async_playwright() as p:
           # manual browser setup

   # New
   class TestSomething(BasePlaywrightTest):
       async def test_something(self, browser_setup):
           page = browser_setup
   ```

2. **Replace hardcoded waits:**
   ```python
   # Old
   await page.wait_for_timeout(5000)

   # New
   await self.wait_for_app_ready(page)
   ```

3. **Update assertions to be flexible:**
   ```python
   # Old
   assert row_count == 150

   # New
   assert row_count > 0 and row_count < 10000
   ```

4. **Use proper fixtures:**
   ```python
   # Old
   await page.goto("file:///static/dashboard.html")

   # New
   await self.wait_for_app_ready(page)  # Handles navigation + waiting
   ```

## 🔧 Configuration

### pytest.ini
Global pytest configuration including:
- Test discovery patterns
- Default options
- Custom markers
- Asyncio mode

### conftest.py
Global fixtures including:
- Backend server management
- Browser configuration
- API base URLs

### requirements.txt
Python dependencies including:
- pytest and pytest-playwright
- Helper libraries (requests, psutil)

## 📈 Best Practices

1. **Use the right test type:**
   - Unit tests for component logic
   - Integration tests for end-to-end flows

2. **Make tests resilient:**
   - Use flexible assertions
   - Wait for conditions, not fixed times
   - Handle dynamic data gracefully

3. **Keep tests fast:**
   - Use mocking for unit tests
   - Group related assertions
   - Avoid unnecessary waits

4. **Make tests maintainable:**
   - Use the base class utilities
   - Leverage test helpers
   - Add descriptive test names and docstrings

5. **Debug effectively:**
   - Use headed mode for development
   - Check console logs
   - Capture debug info on failures

## 🆘 Troubleshooting

### Backend Won't Start
- Check if port 3001 is available
- Verify Node.js dependencies are installed
- Check backend logs in conftest.py output

### Tests Time Out
- Increase timeout values in wait methods
- Check if API endpoints are responding
- Verify network connectivity

### Browser Issues
- Run `playwright install` to update browsers
- Check browser compatibility
- Try different browser types (chromium, firefox, webkit)

### Data Issues
- Verify API endpoint returns expected data structure
- Check database has been seeded
- Validate API response format matches frontend expectations