# FastAPI Backend Initialization

## Setup Instructions

1. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the FastAPI app**:
   ```bash
   uvicorn backend.main:app --reload
   ```
   - The app will be available at [http://127.0.0.1:8000](http://127.0.0.1:8000)
   - Interactive API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

   > **Note:** If you see import errors, make sure you are running from the parent directory and using the module path (`backend.main:app`).

## Minimal FastAPI Example

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}
```
