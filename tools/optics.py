# Visible-band samples in micrometres, n and k. See the reference record.
AL=[(.61993,1.3660,7.4052),(.56357,1.0728,6.7839),(.47687,.72780,5.7781)]
def optical():
    l=.589
    n=(1+1.4182*l*l/(l*l-.021304))**.5
    f0=[((a-1)**2+b*b)/((a+1)**2+b*b) for _,a,b in AL]
    return dict(polycarbonateIOR=n,siliconeIOR=1.413,
                aluminiumF0=f0,aluminiumRGB=bytes(round(255*(1.055*v**(1/2.4)-.055)) for v in f0).hex())
