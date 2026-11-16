import pandas as pd
import inspect
import thermo
import matplotlib.pyplot as plt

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
cp12 = thermo.cpavg(T1, T2, cpdata)
    # errors with cp23-cpe1

# compressor work
Wc = thermo.compressor_work(T1, T2, data['m'], cp12)
calcs['Wc'] = Wc
print(f"-Compressor work: {Wc:>10.2f} kW")

# turbine work
Wt = thermo.turbine_work(T4, T3, data['m'], data['cp'])
calcs['Wt'] = Wt
print(f"-Turbine work: {Wt:>13.2f} kW")

# combustion heat
Qi = thermo.combustion_heat(T2, T3, data['m'], data['cp'])
calcs['Qi'] = Qi
print(f"-Combustion heat: {Qi:>10.2f} kW")

# exhaust heat
Qo = thermo.exhaust_heat(Te, T1, data['m'], data['cp'])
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
nheat = thermo.nc(T1, Te)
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
Wgheat = thermo.heat_power(WN, nheat)
calcs['Wgheat'] = Wgheat
print(f"-Exhaust heat power: {Wgheat:>7.2f} kW")

# exhaust KE power
WgKE = thermo.KE_power(WN, nKE)
calcs['WgKE'] = WgKE
print(f"-Exhaust KE power: {WgKE:>9.2f} kW")

# thrust loss
FL = thermo.FL(data['Pj'], WgKE)
calcs['FL'] = FL
print(f"-Thrust loss ratio: {FL:>8.2f}")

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

# calculations tbl
calcsdf = pd.DataFrame(list(calcs.items()), columns=['Variable', 'Value'])
calcsdf.to_excel("jetcatcalculations.xlsx", sheet_name="Results", index=False)
