import numpy as np
a=np.loadtxt('glacier.csv',delimiter=',',skiprows=1)
assert a.shape==(1440,16)
assert np.all(np.diff(a[:,9])>0)
assert np.all(np.diff(a[:,10:13],axis=0)>=0)
for k in range(5):
    r=a[k*288:(k+1)*288]
    assert (np.ptp(r[:,4])<.001 if k%2==0 else np.ptp(r[:,4])>50)
    for j in [0,96,192]:
        assert r[j+53,3]>r[j,3] and r[j+95,3]<r[j+53,3]
for i in range(0,1344,96):
    assert abs(a[i,3]+a[i,5]*96*a[i,4]-a[i+96,3])<.001
print('15 cycles, stable/retreat sequence, annual budgets, positive ice motion and moraine growth verified.')
