"""Hand-written replicators, padded to 64 bytes by the caller."""
# From arXiv 2406.19108v2, section 3.2 (25 bytes).
RSUBLEQ4_PAPER = [9,16,20,4, 4,5,19,4, 0,0,12,4, -3,-3,9,4, -8,8,-7,-12, 0,-1,-1,-64,-73]

def subleq_ours():
    """51 bytes. NOT the paper's 60-byte program, which was never published.
    Sets its pointers, then copies byte s to byte s+64 for s = 0..63 and halts."""
    Z, ONE, OFF = 48, 49, 50                 # scratch, constant -1, constant -64
    D1, D2, S, D3 = 24, 25, 28, 30           # pointer operands inside the copy loop
    L, HALT = 24, 255
    ins = [(D1,D1),(D1,OFF),(D2,D2),(D2,OFF),(D3,D3),(D3,OFF),(S,S),(Z,Z),   # d = 64, s = 0, z = 0
           (0,0),(Z,0),(0,Z),                                               # t[d]=0; z=-t[s]; t[d]-=z
           (D1,ONE),(D2,ONE),(S,ONE),(D3,ONE),(Z,Z)]                        # advance pointers; z=0, loop
    code = [x for k,(a,b) in enumerate(ins) for x in (a, b, 3*k+3)]
    code[14*3+2] = HALT                      # d reached 128, i.e. all 64 bytes copied
    code[15*3+2] = L
    return code + [0, 255, 192]

SUBLEQ_OURS = subleq_ours()

# The commonest program in full-size BFF seed 5 (engine 74bff971cfcd, epoch 8,769). It copies itself mirrored and one byte off,
# so a byte-for-byte comparison scores it as a non-copier.
BFF_OFF_BY_ONE = bytes.fromhex('ff013cff0d70c7b54f2c435bcf5bb62cc38e7dff1f3c5d380682b12d2f7928f56991a1b04651a014bc7fbf6d9ad05d3c03cb7d988d2c025bdf5ba32c6a873c7f')
# Made for the half_start language, whose second head starts at byte 64.
HALF_START_LOOP = b'[.>}]'        # copies forward until it meets a zero byte
HALF_START_SECOND = b'[,>}]'      # the same, but it only works from the second half of the tape
HALF_START_FILLER = b'[.}]'       # writes one byte over everything, itself included: not a copier
