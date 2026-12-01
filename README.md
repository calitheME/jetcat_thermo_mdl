# Jetcat P100-RX Cold-air Standard Brayton Cycle Calculator
This python script was created for the Aerospace Propulsion & Outreach Program (APOP) by the University of Oklahoma's Team 1 2026 for the preliminary thermodynamic analysis of the Jetcat P100-RX engine 
to study different power generation methods. It may be adapted to other engines by editing the engine parameters excel file. A plot is generated displaying the theoretical power generated per method as 
well as a pie chart showing the percentage of thrust lost by using the kinetic energy extraction from the exhaust gases method. Note that the first chart displayed when the script is ran is specific heat
 vs. process which is meant to determine is varying or constant specific heat (air standard or cold-air standard) analysis is necessary. If air standard is necessary, just read the *swap* instructions in the 
 main.py file. The main.py file contains all instruction needed.
 
# Instructions
   -Needed packages: pandas, matplotlib, openpyxl (download with pip)<br>
   -Edit engine_parameters.csv from the repository to suit your engine parameters<br>
   -Run main.py to generate results (3 plots and an Excel file)<br>

# Background
<img width="622" height="441" alt="image" src="https://github.com/user-attachments/assets/982a91c9-ad38-4e13-9715-3170af60b8d5" />
