# Green-Haven-AI

## Setup and Usage Instructions

To run the Green-Haven-AI project, follow these steps:

1. **Ensure Python 3.12 is installed.**
   - The project requires Python version 3.12. You can check your version with:
     ```
     python3 --version
     ```

2. **Create a virtual environment using Python 3.12:**
   ```
   python3 -m venv venv
   ```

3. **Activate the virtual environment:**
   - **On macOS/Linux:**
     ```
     source venv/bin/activate
     ```
   - **On Windows:**
     ```
     venv\Scripts\activate
     ```

4. **Install the project dependencies:**
   ```
   pip install -r requirements.txt
   ```

5. **Run the main script to compute green scores and estimated costs:**
   ```
   python epic_5_green_score_cost.py
   ```

6. **Output:**
   - The script will print the green factor score and the estimated cost per roof to the terminal or console.
sudo systemctl daemon-reload
sudo systemctl enable greenhaven
sudo systemctl start greenhaven