


def pp(p, n, gamma):
    return p*gamma + (1-n)*(1-gamma)

def nn(p, n, gamma):
    return (1-p)*gamma + n*(1-gamma)

def P(p, n, gamma):
    return p*gamma/(p*gamma + (1-n)*(1-gamma))


def N(p, n, gamma):
    return (1-p)*gamma/((1-p)*gamma + n*(1-gamma))


def Pinv(p, n, gamma):
    return (gamma*n-gamma)/(gamma*p-gamma+gamma*n-p)

def Ninv(p, n, gamma):
    return (-gamma*n)/(gamma-gamma*p-gamma*n+p-1)

def ub(p, n, R, T, t, C):
    return (n*T-C)/(n*T+(1-p)*(R-(T+t)))


def lb(p, n, R, T, t, C):
    return (T*(1-n)+C)/(T*(1-n)+p*(R-(T+t)))


def is_simple(p, n, R, T, t, C):
    #print("lower bound: " + str(lb(p, n, R, T, t, C)))
    #print("upper bound: " + str(ub(p, n, R, T, t, C)))
    #print("pos from lower: " + str(P(p, n, lb(p, n, R, T, t, C))))
    #print("neg from upper: " + str(N(p, n, ub(p, n, R, T, t, C))))
    return P(p, n, lb(p, n, R, T, t, C)) >= ub(p, n, R, T, t, C) and  N(p, n, ub(p, n, R, T, t, C)) <= lb(p, n, R, T, t, C)


def choice_curve(choice1, choice2, p, n, C):
    """
    choice1: linear function represented by list length two
    choice2: same thing
    """
    return [C+choice2[0]-choice2[0]*n+choice1[0]*n, choice2[0]*p-choice2[0]+choice2[0]*n+choice2[1]*p-choice1[0]*n+choice1[0]-choice1[0]*p+choice1[1]-choice1[1]*p]


def find_intersection(line1, line2):
    if line1[1] == line2[1]:
        exit()
    return (line1[0] - line2[0])/(line2[1] - line1[1])

def is_useless(p, n, R, T, t, C):
    treatment = [T, t]
    risk = [0, R]
    test_curve = choice_curve(risk, treatment, p, n, C)
    if find_intersection(treatment, test_curve) < find_intersection(test_curve, risk):
        return True
    return False


def is_left_semi_simple(p, n, R, T, t, C):
    pass
    treatment = [T, t]
    risk = [0, R]
    test_curve = choice_curve(risk, treatment, p, n, C)
    bound = N(p, n, ub(p, n, R, T, t, C))
    if find_intersection(treatment, test_curve) < find_intersection(test_curve, risk):
        return True
    if find_intersection(risk, test_curve) < bound:
        return False
    while True:
        next_curve = choice_curve(test_curve, risk, p, n, C)
        testinter = find_intersection(next_curve, test_curve)
        riskinter = find_intersection(next_curve, risk)
        if riskinter < testinter:
            print("current test/risk intersection: " + str(testinter))
            if bound < testinter:
                return False
            else:
                test_curve = next_curve
        else:
            return True


def is_right_semi_simple(p, n, R, T, t, C):
    pass
    treatment = [T, t]
    risk = [0, R]
    test_curve = choice_curve(risk, treatment, p, n, C)
    bound = P(p, n, lb(p, n, R, T, t, C))
    if find_intersection(treatment, test_curve) < find_intersection(test_curve, risk):
        return True
    if find_intersection(treatment, test_curve) > bound:
        return False
    while True:
        next_curve = choice_curve(test_curve, treatment, p, n, C)
        testinter = find_intersection(next_curve, test_curve)
        treatinter = find_intersection(next_curve, treatment)
        if treatinter > testinter:
            print("current test/treat intersection: " + str(testinter))
            if bound < testinter:
                return False
            else:
                test_curve = next_curve
        else:
            return True


def get_would_be_series_curve(p, n, R, T, t, C):
    def curve(x):
        single = choice_curve([0, R], [T, t], p, n, C)

        min_so_far = -1
        min_value = 99999999999999999999999999999999999999999999999999999999999999999999999999

        for i in range(5):
            if i == 0:
                test = R*x
            elif i == 1:
                test = T+t*x
            elif i == 2:
                test = single[0] + single[1]*x
            elif i == 3:
                test = (C+C*pp(p, n, x)+nn(p, n, x)*R*N(p, n, x)+pp(p, n, x)*pp(p, n, P(p, n, x))*(T+t*(P(p, n, P(p, n, x)))))/(1-pp(p, n, x)*nn(p, n, P(p, n, x)))
            else: # i == 4
                test = (C+C*nn(p, n, x)+pp(p, n, x)*(T+t*P(p, n, x))+nn(p, n, x)*nn(p, n, N(p, n, x))*R*N(p, n, N(p, n, x)))/(1-nn(p, n, x)*pp(p, n, N(p, n, x)))

            #print(str(test))

            if test < min_value:
                min_so_far = i
                min_value = test
        return min_value, min_so_far

    return curve


def main():
    print(str(P(0.7, 0.7, 0.2137 )))
    print(str(P(0.7, 0.7, P(0.7, 0.7, 0.2137 ))))
    p = 0.1
    n = 1
    R = 100
    T = 30
    t = 10
    C = 1.5
    print("is useless: " + str(is_useless(p, n, R, T, t, C)))
    print("is simple:" + str(is_simple(p, n, R, T, t, C)))
    print("is right-semisimple: " + str(is_right_semi_simple(p, n, R, T, t, C)))
    print("initial upper bound: " + str(ub(p, n, R, T, t, C)))
    print("upper reach of lower bound: " + str(P(p, n, lb(p, n, R, T, t, C))))

    testprob = 0.25
    #print(Pinv(p, n, P(p, n, testprob)))
    #print(P(p, n, Pinv(p, n, testprob)))
    #print("" + str(Ninv(p, n, N(p, n, testprob))))
    #print(N(p, n, Ninv(p, n, testprob)))

    c1 = [0, 100]
    c2 = [30, 10]
    print("intersection: " + str(find_intersection(c1, c2)))
    for i in range(10):
        print("Curve " + str(i) + ":" + str(c1))
        c1 = choice_curve(c1, c2, 0.1, 1, 1.5)

    print("choice: " + str(choice_curve([0, 100], [30, 10], 0.1, 1, 1)))


def main2():
    r = [0, 100]
    t = [30, 10]

    t1 = choice_curve(r, t, 0.6, 0.6, 1)
    t2 = choice_curve(r, t, 0.9, 0.6, 1)


    print("t1"+str(t1))
    print("t2"+str(t2))

    t1_first_low = choice_curve(r, t2, 0.6, 0.6, 1)
    t2_first_1 = choice_curve(r, t1, 0.9, 0.6, 1)

    print("t1_first_low"+str(t1_first_low))
    print("t2_first_1"+str(t2_first_1))

print("HI")

if __name__ == "__main__":
    main2()