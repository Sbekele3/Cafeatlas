# Cafeatlas
Atlanta Coffee Map
This is a lightweight Python project that can either generate a static HTML map or run a Flask app for exploring coffee shops in the Atlanta area.

Tech Stack
This project uses the following tools and technologies:

Python for the main application logic and data processing
Flask to run the local web app and serve the filtered coffee map
HTML, CSS, and JavaScript for the user interface in the browser
Leaflet.js to display the interactive map
OpenStreetMap for map tiles and place data
Overpass API to query live cafe and coffee shop data from OpenStreetMap
GitHub to store, version, and share the code
Visual Studio Code (VS Code) as the recommended code editor for running and editing the project
What It Does
Queries live cafe and coffee-shop data from OpenStreetMap using the Overpass API
Centers the map on downtown Atlanta
Offers a Flask interface with filters for search, neighborhood, roasters, and website availability
Still writes a browser-friendly standalone HTML file with clickable markers
Falls back to a starter list of Atlanta-area coffee shops if the live request fails
How The Project Works
The Flask app starts a local web server on your computer. When you open the app in your browser, Flask renders the page and passes coffee shop data into the HTML template.

The app tries to pull live coffee shop data for the Atlanta area from OpenStreetMap through the Overpass API. If the live request does not work, the app uses a fallback list of coffee shops so the map still loads.

The interactive map is displayed using Leaflet, which places markers on top of OpenStreetMap tiles. The filter form lets you narrow results by text search, neighborhood, roaster-only shops, and whether a shop has a website listed.

Project Files
app.py runs the Flask web application
coffee_data.py loads coffee shop data and handles filtering
templates/index.html contains the map page and filter interface
generate_map.py creates a standalone HTML map without running Flask
requirements.txt lists Python packages needed for the Flask app
README.md explains how to install, run, and understand the project
GitHub And VS Code Workflow


Fork or create a repository on GitHub.
Clone that repository onto your computer.
Open the repository folder in VS Code.
Add these project files into that folder.
Open the built-in terminal in VS Code.
Install the dependencies.
Run the Flask app locally.
