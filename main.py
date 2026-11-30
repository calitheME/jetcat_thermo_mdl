import pandas as pd
import inspect
import thermo
import matplotlib.pyplot as plt

# jetcat P100-RX thermodynamic analysis calculator
#   -needed packages: pandas, matplotlib, openpyxl (download with pip)
#   -edit engine_parameters.csv from the repository to suit your engine parameters
#   -run main.py to generate results (3 plots and an Excel file)


# excel parameter data extraction
df = pd.read_csv("engine_parameters.csv")
data = dict(zip(df['variable name'], df['value']))
cpdata = dict(zip(df['temp K'], df['cp']))
calcs = {}

# assumptions
print("\nCold-air standard preliminary thermodynamic analysis of Jetcat P100-RX:")
print("    *constant specific heat,\n    *air = ideal gas,\n    *combustion = heat addition,\n    *exhaust = heat rejection,\n    *reversible process")
print("\nCalculations:")

# temps
sig = inspect.signature(thermo.temps)
kwargs = {k: data[k] for k in sig.parameters.keys()}
T1 = data['T1']
Te = data['Te']
T2, T3, T4 = thermo.temps(**kwargs)
print(f"-Temperatures: T2={T2:>6.2f} K, T3={T3:>6.2f} K, T4={T4:>6.2f} K")
calcs['T2'] = T2
calcs['T3'] = T3 
calcs['T4'] = T4

# average specific heats
#     if average varies significantly, follow the *swap* comments below
cp12 = thermo.cpavg(T1, T2, cpdata)
cp23 = thermo.cpavg(T2, T3, cpdata)
cp34 = thermo.cpavg(T3, T4, cpdata)
cp4e = thermo.cpavg(T4, Te, cpdata)
cpe1 = thermo.cpavg(Te, T1, cpdata)
print(f"-Average specific heats: cp12={cp12:>6.2f} kJ/kg.K, cp23={cp23:>6.2f} kJ/kg.K, cp34={cp34:>6.2f} kJ/kg.K, cp4e={cp4e:>6.2f} kJ/kg.K, cpe1={cpe1:>6.2f} kJ/kg.K")

# compressor work
Wc = thermo.compressor_work(T1, T2, data['m'],  data['cp']) # *swap* data['cp'] for cp12
calcs['Wc'] = Wc
print(f"-Compressor work: {Wc:>10.2f} kW")

# turbine work
Wt = thermo.turbine_work(T4, T3, data['m'],  data['cp']) # *swap* data['cp'] for cp34
calcs['Wt'] = Wt
print(f"-Turbine work: {Wt:>13.2f} kW")

# combustion heat
Qi = thermo.combustion_heat(T2, T3, data['m'], data['cp']) # *swap* data['cp'] for cp23
calcs['Qi'] = Qi
print(f"-Combustion heat: {Qi:>10.2f} kW")

# exhaust heat
Qo = thermo.exhaust_heat(Te, T1, data['m'], data['cp']) # *swap* data['cp'] for cpe1
calcs['Qo'] = Qo
print(f"-Exhaust heat: {Qo:>13.2f} kW")

# net work
WN = thermo.net_work(calcs['Wt'], calcs['Wc'])
calcs['WN'] = WN
print(f"-Net work: {WN:>17.2f} kW")

# jet power
print(f"-Jet power: {data['Pj']:>16.2f} kW")

# thermal eff
nshaft = thermo.nth(WN, Qi)
calcs['nshaft'] = nshaft
print(f"-Shaft efficiency: {nshaft:>9.2f}")

# carnot eff
nheat = thermo.nc(Qo, Qi)
calcs['nheat'] = nheat
print(f"-Carnot efficiency: {nheat:>8.2f}")

# betz eff
nKE = data['nb']
calcs['nKE'] = nKE
print(f"-Exhaust KE efficiency: {nKE:>3.2f}")

# shaft power
Wgshaft = thermo.shaft_power(WN, nshaft)
calcs['Wgshaft'] = Wgshaft
print(f"-Shaft power: {Wgshaft:>14.2f} kW")

# exhaust heat power
Wgheat = thermo.heat_power(Qo, nheat)
calcs['Wgheat'] = Wgheat
print(f"-Exhaust heat power: {Wgheat:>7.2f} kW")

# exhaust KE power
WgKE = thermo.KE_power(data['Pj'], nKE)
calcs['WgKE'] = WgKE
print(f"-Exhaust KE power: {WgKE:>9.2f} kW")

# thrust loss
FL = thermo.FL(data['Pj'], WgKE)
calcs['FL'] = FL
print(f"-Thrust loss ratio: {FL:>8.2f}")

# summary plots/tables
# average specific heat plt
plt.figure(figsize=(10, 6))
plt.plot([1, 2, 3, 4, 5], [cp12, cp23, cp34, cp4e, cpe1], marker='o')
plt.title('Average Specific Heats', weight='bold')
plt.xlabel('Process', weight='bold')
plt.ylabel('Specific Heat (kJ/kg.K)', weight='bold')
plt.show()

# power gen by method plt
methods = ['shaft', 'heat', 'KE']
Wg = [Wgshaft, Wgheat, WgKE]
plt.bar(methods, Wg)
plt.title('Power Generation by Method', weight='bold')
plt.xlabel('Method', weight='bold')
plt.ylabel('Power (kW)', weight='bold')
plt.show()

# thrust tradeoff plt
labels = ['Thrust Lost', 'Useful Thrust']
values = [FL, 1-FL]

plt.pie(
    values, 
    labels=labels, 
    autopct='%1.1f%%', 
    startangle=90
)
plt.title('Thrust Tradeoff', weight='bold')
plt.axis('equal')
plt.show()

# calculations tbl (excel file downloads, doesn't automatically open)
calcsdf = pd.DataFrame(list(calcs.items()), columns=['Variable', 'Value'])
calcsdf.to_excel("jetcatcalculations.xlsx", sheet_name="Results", index=False)
