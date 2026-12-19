# 🍃 PantryPal – Your Smart Kitchen Assistant

PantryPal is an AI-powered kitchen assistant that helps people make better use of the ingredients they already have at home.

Sometimes we buy groceries and forget about certain ingredients until they expire. This leads to unnecessary food waste. I wanted to work on a solution that could help people manage their pantry, find recipes using available ingredients, and reduce food waste.

That's where **PantryPal** comes in!

Live Demo

Want to try PantryPal?

[🍃 Open PantryPal – Your Smart Kitchen Assistant](https://pantrypalsmartkitchenassistant.streamlit.app/)

You can explore the application and see how it helps turn available kitchen ingredients into recipe ideas.

## What does PantryPal do?

PantryPal helps users turn their available kitchen ingredients into meal ideas instead of letting them go to waste.

With PantryPal, users can:

- Add ingredients they currently have in their kitchen.
- Mark ingredients that should be used soon.
- Get AI-generated recipes based on available ingredients.
- Choose their preferred cuisine and dietary preferences.
- Select the number of servings.
- Follow step-by-step cooking instructions.
- See which additional ingredients they need to complete a recipe.
- Get useful ideas for making better use of leftovers.

## Technologies Used

- **Python** – Main programming language.
- **Streamlit** – Used to build the web application.
- **Groq API** – Used to generate AI-powered recipe suggestions.
- **Pandas** – Used for handling and managing data.

## Our Goal

The main goal of PantryPal is to encourage people to reduce food waste and use their groceries more efficiently.

This project is connected to two United Nations Sustainable Development Goals:

- **SDG 2 – Zero Hunger**
- **SDG 12 – Responsible Consumption and Production**
## My Contribution

I was part of the team working on PantryPal during the hackathon. My main responsibility was working on the application files, particularly `app.py` and `requirements.txt`.

Since this was an AI-assisted coding hackathon, I used AI tools to help generate, understand, and refine the code while working on the application.

## What I Learned

This hackathon gave me an opportunity to explore AI-assisted development and understand how AI tools can help turn an idea into a working application.

I also got practical exposure to Python, Streamlit, API integration, and building an AI-powered project. Most importantly, I learned how to use AI as a development assistant while working towards solving a real-world problem.

## Running the Project Locally

1. Clone this repository:

   ```bash
   git clone https://github.com/muzna-naved/PantryPal.git
   ```

2. Open the project folder:

   ```bash
   cd PantryPal
   ```

3. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Activate the virtual environment (Windows):

   ```powershell
   .venv\Scripts\Activate
   ```

5. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

6. Add your Groq API key to Streamlit secrets. Create a file named `.streamlit/secrets.toml`:

   ```toml
   GROQ_API_KEY = "your_groq_api_key"
   ```

7. Run the application:

   ```bash
   streamlit run app.py
   ```

## A Small Step Towards Less Food Waste!

PantryPal is a project I worked on as part of a group hackathon. It gave me an opportunity to explore AI integration and build something that focuses on a real-world problem.

Thanks for checking out my project! 💚
