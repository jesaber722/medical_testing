import numpy
import matplotlib.pyplot as plt
import health
import healthcheck
from matplotlib.patches import Patch


RISK = 100

TREATMENT_COST = 30
TREATMENT_FAILURE_RATE = 0.1
TREATMENT_FAILURE_RISK = 100
TREATMENT_REQUIREMENT_THRESHHOLD = -1

POS_GIVN_POS = 0.5455
NEG_GIVN_NEG = 0.53238497
TEST_COST = 0.4

FINENESS = 100000

ROUNDS = 1000


class MedicalTest:
    def __init__(self, pos_givn_pos, neg_givn_neg, cost):
        self.pos_givn_pos = pos_givn_pos
        self.neg_givn_neg = neg_givn_neg
        self.cost = cost

    def __str__(self):
        return f"Medical Test Details:\nSensitivity (Positive given Positive):{self.pos_givn_pos}\nSpecificity (Negative given Negative): {self.neg_givn_neg}\nCost:${self.cost}"


class Treatment:
    def __init__(self, cost, failure_rate, risk, requirement):
        self.cost = cost
        self.failure_rate = failure_rate
        self.risk = risk
        self.requirement = requirement


def find_curve_multiple( base, iters, fineness, tests, risk, treatment):
    base = [base]
    label = numpy.zeros(fineness)
    next = numpy.zeros(fineness)
    final_round = 0
    for j in range(iters):
        print(str(j))
        next = numpy.zeros(fineness)
        for i in range(fineness):
            prob = i/(fineness-1)
            min_so_far = 99999999999999999999999999999999999999999999999999999
            best_test_no = -3
            for k in range(len(tests)):
                new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                test_again_payoff = (test_pos)*base[len(base)-1][new_pos_ind] + ((1-test_pos))*base[len(base)-1][new_neg_ind] + tests[k].cost
                if test_again_payoff < min_so_far:
                    min_so_far = test_again_payoff
                    best_test_no = k
            if risk*prob < treatment.requirement:
                if risk*prob < min_so_far:
                    #print("1")
                    next[i] = risk*prob
                    label[i] = 0
                else:
                    #print("2")
                    next[i] = min_so_far
                    label[i] = 2 + best_test_no
            else:
                if risk*prob < treatment.failure_rate*(prob*treatment.risk)  + treatment.cost:
                    if risk*prob < min_so_far:
                        #print("3")
                        next[i] = risk*prob
                        label[i] = 0
                    else:
                        #print("4")
                        next[i] = min_so_far
                        label[i] = 2 + best_test_no
                else:
                    if treatment.failure_rate*(prob*treatment.risk)  + treatment.cost< min_so_far:
                        #print("5")
                        next[i] = treatment.failure_rate*(prob*treatment.risk) + treatment.cost
                        label[i] = 1
                    else:
                        #print("6")
                        next[i] = min_so_far
                        label[i] = 2 + best_test_no
        progress = False
        for j in range(fineness):
            if base[len(base)-1][j] != next[j]:
                progress = True
                break
        if not progress:
            print("FINAL" + str(j))
            break
        base.append( next)
    return base, final_round, label
        #print("ris"+str(risk_zone_boundary))
        #print("tre"+str(treatment_zone_boundary))

   


def find_curve_iter_hist(bound, base, iters, fineness, pos_givn_pos, neg_givn_neg, test_cost, risk, treatment_cost, treatment_failure_rate, treatment_failure_risk, treatment_requirement_threshhold):
    base = [base]
    next = numpy.zeros(fineness)
    final_round = 0
    risk_zone_boundary = 0
    treatment_zone_boundary = -1
    bounds = [(bound, bound)]
    for j in range(iters):
        risk_zone_boundary = 0
        treatment_zone_boundary = -1
        next = numpy.zeros(fineness)
        for i in range(fineness):
            prob = i/(fineness-1)
            new_prob_if_pos = pos_givn_pos*prob/((pos_givn_pos*prob)+(1-neg_givn_neg)*(1-prob))
            new_prob_if_neg = (1-pos_givn_pos)*prob/(((1-pos_givn_pos)*prob)+neg_givn_neg*(1-prob))
            new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
            new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
            test_again_payoff = prob*base[len(base)-1][new_pos_ind] + (1-prob)*base[len(base)-1][new_neg_ind] + test_cost
            if i/(fineness-1) < treatment_requirement_threshhold:
                next[i] = min(risk*(i/(fineness-1)), test_again_payoff)
            else:
                next[i] = min(risk*(i/(fineness-1)), treatment_cost + treatment_failure_rate*(i/(fineness-1)*treatment_failure_risk), test_again_payoff)
            if next[i] == risk*(i/(fineness-1)):
                risk_zone_boundary = i
            if next[i] == treatment_cost + treatment_failure_rate*(i/(fineness-1)*treatment_failure_risk) and treatment_zone_boundary == -1:
                treatment_zone_boundary = i
        progress = False
        for j in range(fineness):
            if base[len(base)-1][j] != next[j]:
                progress = True
                break
        final_round = j
        if not progress:
            break
        base.append( next)
        #print("ris"+str(risk_zone_boundary))
        #print("tre"+str(treatment_zone_boundary))
        bounds.append((risk_zone_boundary, treatment_zone_boundary))
   
    return base, final_round, bounds


def find_curve_iter(base, iters, fineness, pos_givn_pos, neg_givn_neg, test_cost, risk, treatment_cost, treatment_failure_rate, treatment_failure_risk, treatment_requirement_threshhold):
    next = numpy.zeros(fineness)
    final_round = 0
    risk_zone_boundary = 0
    treatment_zone_boundary = -1
    for j in range(iters):
        risk_zone_boundary = 0
        treatment_zone_boundary = -1
        next = numpy.zeros(fineness)
        for i in range(fineness):
            prob = i/(fineness-1)
            new_prob_if_pos = pos_givn_pos*prob/((pos_givn_pos*prob)+(1-neg_givn_neg)*(1-prob))
            new_prob_if_neg = (1-pos_givn_pos)*prob/(((1-pos_givn_pos)*prob)+neg_givn_neg*(1-prob))
            new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
            new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
            test_again_payoff = prob*base[new_pos_ind] + (1-prob)*base[new_neg_ind] + test_cost
            if i/(fineness-1) < treatment_requirement_threshhold:
                next[i] = min(risk*(i/(fineness-1)), test_again_payoff)
            else:
                next[i] = min(risk*(i/(fineness-1)), treatment_cost + treatment_failure_rate*(i/(fineness-1)*treatment_failure_risk), test_again_payoff)
            if next[i] == risk*(i/(fineness-1)):
                risk_zone_boundary = i
            if next[i] ==  treatment_cost + treatment_failure_rate*(i/(fineness-1)*treatment_failure_risk) and treatment_zone_boundary == -1:
                treatment_zone_boundary = i
        progress = False
        for j in range(fineness):
            if base[j] != next[j]:
                progress = True
                break
        final_round = j
        if not progress:
            break
        base = next
   
    return base, final_round, (risk_zone_boundary, treatment_zone_boundary)
   
       


def find_curve_global(outcome):
    #print("OUT" + str(outcome))
    n_outcome = numpy.zeros(FINENESS)

    for i in range(FINENESS):
        prob = i/(FINENESS-1)
        new_prob_if_pos = POS_GIVN_POS*prob/((POS_GIVN_POS*prob)+(1-NEG_GIVN_NEG)*(1-prob))
        new_prob_if_neg = (1-POS_GIVN_POS)*prob/(((1-POS_GIVN_POS)*prob)+NEG_GIVN_NEG*(1-prob))
        new_pos_ind = int((FINENESS-1)*new_prob_if_pos+0.5)
        new_neg_ind = int((FINENESS-1)*new_prob_if_neg+0.5)
        test_again_payoff = prob*outcome[new_pos_ind] + (1-prob)*outcome[new_neg_ind] + TEST_COST
        n_outcome[i] = min(RISK*(i/(FINENESS-1)), TREATMENT_COST + TREATMENT_FAILURE_RATE*(i/(FINENESS-1)*TREATMENT_FAILURE_RISK), test_again_payoff)



    progress = False

    for i in range(FINENESS):
        if outcome[i] != n_outcome[i]:
            progress = True
            break
   

    return n_outcome, progress


def get_base(fineness, risk, treatment_cost, treatment_failure_rate, treatment_failure_risk, treatment_requirement_threshhold):
    base = numpy.zeros(fineness)
    bound = -1
    #print("trt"+str(treatment_requirement_threshhold))
    for i in range(fineness):
        #print(str(i))
        #print(str(i/(fineness-1)))

        if i/(fineness-1) < treatment_requirement_threshhold:
            base[i] = risk*(i/(fineness-1))
        else:
            #print(str(i))
            base[i] = min(risk*(i/(fineness-1)), treatment_cost + treatment_failure_rate*(i/(fineness-1)*treatment_failure_risk))
       
        #if bound == -1 and base[i] == TREATMENT_COST + TREATMENT_FAILURE_RATE*(i/(FINENESS-1)*TREATMENT_FAILURE_RISK):
            #print("setting bound" + str(i))
            #bound = i
    bound = fineness-1

    #print(str(base[bound-1]))
    #print(str(treatment_cost + treatment_failure_rate*((bound-1)/(fineness-1)*treatment_failure_risk)))

    while base[bound-1] == treatment_cost + treatment_failure_rate*((bound-1)/(fineness-1)*treatment_failure_risk):
        bound -= 1

    #plt.figure()
    #plt.plot(range(0,fineness), base)
    #plt.show()
    #print("bound"+str(bound))
    #print(str(base[6000]))
   
    return base, bound


def plot_hist(curves, iters, bounds):
    #print(str(treat_bound) + "tb")
    #print(str(len(curve)) + "leln")

    fineness = len(curves[0])
    l = len(curves)

    root = l**(1/4)

    plot_n1 = False
    plot_n2 = False
    plot_n3 = False

    if l <= 2:
        pass
    elif l == 3:
        plot_n1 = True
        n1 = 1
    elif l == 4:
        plot_n1 = True
        plot_n2 = True
        n1 = 1
        n2 = 2
    elif l == 5:
        plot_n1 = True
        plot_n2 = True
        plot_n3 = True
        n1 = 1
        n2 = 2
        n3 = 3
    else:
        plot_n1 = True
        plot_n2 = True
        plot_n3 = True
        root = l**(1/4)

        n1 = int(root)
        n2 = int(root**2)
        n3 = int(root**3)


    #print("bounds[0][0]"+str(bounds[0][0]))

    # risk
   
    x_risk = list(range(0, bounds[0][0] + 1))

    for i in range(len(x_risk)):
        x_risk[i] /= (fineness-1)
   
    plt.plot(x_risk, curves[0][:bounds[0][0]+1], label="risk", color="green")

    # treat

    x_treat = list(range(bounds[0][0], fineness))

    for i in range(len(x_treat)):
        x_treat[i] /= (fineness-1)

    plt.plot(x_treat, curves[0][bounds[0][0]:fineness], label="treat", color="red")

    #n1
    if plot_n1:
        x = list(range(bounds[n1][0], bounds[n1][1] + 1))
        for i in range(len(x)):
            x[i] /= (fineness-1)
        #print("plto n1")
        plt.plot(x, curves[n1][bounds[n1][0]:bounds[n1][1]+1], label="round: "+str(n1), color="#8888FF")

    #n2
    if plot_n2:
        x = list(range(bounds[n2][0], bounds[n2][1] + 1))
        for i in range(len(x)):
            x[i] /= (fineness-1)
        plt.plot(x, curves[n2][bounds[n2][0]:bounds[n2][1]+1], label="round: "+str(n2), color="#5555FF")

    #n3
    if plot_n3:
        x = list(range(bounds[n3][0], bounds[n3][1] + 1))
        for i in range(len(x)):
            x[i] /= (fineness-1)
        plt.plot(x, curves[n3][bounds[n3][0]:bounds[n3][1]+1], label="round: "+str(n3), color="#2222FF")

    #final
    if len(curves) > 1:
        x = list(range(bounds[len(bounds) - 1][0], bounds[len(bounds) - 1][1] + 1))
        for i in range(len(x)):
            x[i] /= (fineness-1)
        plt.plot(x, curves[len(curves) - 1][bounds[len(bounds) - 1][0]: bounds[len(bounds) - 1][1] + 1], label="final("+str(len(curves)-1)+")", color= "#0000FF")


    plt.title('Harm vs probability of disease')
    plt.xlabel('probability of disease')
    plt.ylabel('harm')
    plt.legend(loc='best')
    plt.grid(True)
    plt.show()


def plot_curve(curve, iters, risk_bound, treat_bound):
    #print(str(treat_bound) + "tb")
    #print(str(len(curve)) + "leln")
    fineness = len(curve)
    x_r = list(range(risk_bound + 1))
    x_test = list(range(risk_bound, treat_bound + 1))
    x_treat = list(range(treat_bound, fineness))
    for i in range(len(x_r)):
        x_r[i] /= (fineness-1)

    for i in range(len(x_test)):
        x_test[i] /= (fineness-1)
   
    for i in range(len(x_treat)):
        x_treat[i] /= (fineness-1)
   
    #print(str(len(x_treat)))
    #print(str(len(curve[treat_bound:fineness])))

    plt.figure()

    plt.plot(x_r, curve[:risk_bound+1], label="risk", color="green")
    plt.plot(x_test, curve[risk_bound:treat_bound+1], label="test", color="blue")
    plt.plot(x_treat, curve[treat_bound:fineness], label="treatment", color="red")
    plt.title('Harm vs probability of disease')
    plt.xlabel('probability of disease')
    plt.ylabel('harm')
    plt.legend(loc='best')
    plt.grid(True)
    plt.show()


def plot_curve2(x, curve, labels=None, colors=None, descs=None):
    """
    plot curve over x.
    If labels is None, colors should be either None or a single color.
    If labels is None, descs should be either None or a single description.
    Otherwise, both should be dictionaries whose key is a label.
    """
    print(list(labels) == None)
    #print("LOL")
    if list(labels) == None:
        if colors == None and descs == None:
            plt.plot(x, curve)
        elif colors == None:
            plt.plot(x, curve, label=descs)
        elif descs == None:
            plt.plot(x, curve, color=colors)
        else:
            plt.plot(x, curve, color=colors, label=descs)
        return
    # labels is not None
    if len(x) != len(curve) or len(x) != len(labels):
        print("Incorrect lengths")
        exit()
    start_ind = 0
    current_label = labels[start_ind]
    if current_label - int(current_label) != 0:
        raise Exception()
    current_label = int(current_label)
    if len(x) <= 1:
        return
    for i in range(1, len(x)):
        if labels[i] != current_label or i == len(x) - 1:
            # time to plot
            plt.plot(x[start_ind:i+1], curve[start_ind:i+1], color=colors[current_label], label=descs[current_label])
            start_ind = i
            current_label = labels[i]
        
    



def main():

    """args:
    hist, fineness, pos_givn_pos, neg_givn_neg, test_cost, risk, treat_cost, treat_fail_rate, treat_fail_risk, treat_req_thresh

    """

    base = numpy.zeros(FINENESS)
    for i in range(FINENESS):
        base[i] = FINENESS

    tests = []
    

    #tests.append(MedicalTest(0.8, 0.8, 1))
    #tests.append(MedicalTest(0.99, 0.99, 10))


    

    tests.append(MedicalTest(0.99999, 0.99999, 9))
    tests.append(MedicalTest(0.70, 0.70, 2))
    #tests.append(MedicalTest(0.9, 0.9, 8))
    


    tr = Treatment(30, 0.1, 100, -1)

    #base, final_round, label = find_curve_multiple(base, 1000, FINENESS, tests, 100, tr)
    #scenario = health.SingleTest(100, tr, tests)
    scenario = health.RepeatTest(100, tr, tests) # repeat

    #base, label = scenario.calculate( FINENESS)
    base, _, label = scenario.calculate(1 + 200, FINENESS) # repeat

    current = label[0]

    for i in range(FINENESS):
        if label[i] == current:
            continue
        else:
            print("switching from " + str(current) + " to " + str(label[i]) + " at " + str(i/(FINENESS-1)))
            current = label[i]

    x = list(range(FINENESS))

    for i in range(len(x)):
        x[i] /= (FINENESS - 1)

    #for i in range(FINENESS):
    #    if label[i] == 3:
    #        label[i] = 2

    plt.figure()

    colors = ["red", "blue", "green", "purple", "orange", "yellow"]
    labs = ["Risk", "Treat", "Expensive test", "Cheap test", "Test 3"]
    seen = set()
    current_label = label[0]
    #print("TYPE: " + str(type(current_label)) + "VAL: " + str(current_label))
    start_number = 0
    for i in range(1, len(x)):
        if label[i] != current_label or i == len(x) - 1:
            print(str(current_label))
            if int(current_label) not in seen:
                plt.plot(x[start_number:i], base[start_number:i], color=colors[int(current_label)], label=labs[int(current_label)])
                seen.add(int(current_label))
            else:
                plt.plot(x[start_number:i], base[start_number:i], color=colors[int(current_label)])
            current_label = label[i]
            start_number = i

        color_meanings = {
    'red': 'Explanation for label 0',
    'blue': 'Explanation for label 1',
    'green': 'Explanation for label 2',
    }

    color_patches = [Patch(facecolor=colors[i], label=explanation) for i, (color, explanation) in enumerate(color_meanings.items())]


    #plt.plot(x, base, color="green")
    plt.title('Expected harm vs probability of disease')
    plt.xlabel('Probability of disease ($\\gamma$)')
    plt.ylabel('Expected Harm')
    plt.legend(loc='best')
    plt.grid(True)
    #plt.text(0.06, 1.5, 'Risk', color='red')
    #plt.text(0.09, 16, 'Test 1', color='green')
    #plt.text(0.29, 26, 'Test 2', color='purple')
    #plt.text(0.64, 32, 'Test 1', color='green')
    #plt.text(0.84, 35.5, 'Treatment', color='blue')
    #plt.savefig('Testing_2.pdf')
    plt.show()






def main2():
    p = 0.7
    n = 0.7
    R = 100
    T = 30
    t = 10
    C = 3

    assumption = healthcheck.get_would_be_series_curve(p, n, R, T, t, C)

    #print("dog"+str(assumption(0.4)))
    #exit()

    x = list(range(FINENESS))

    for i in range(len(x)):
        x[i] /= (FINENESS - 1)

    base = list(range(FINENESS))
    label = list(range(FINENESS))

    for i in range(len(x)):
        base[i], label[i] = assumption(x[i])

    plt.figure()

    colors = ["red", "blue", "green", "yellow", "purple", "orange"]
    current_label = label[0]
    #print("TYPE: " + str(type(current_label)) + "VAL: " + str(current_label))
    start_number = 0
    for i in range(1, len(x)):
        if label[i] != current_label or i == len(x) - 1:
            plt.plot(x[start_number:i], base[start_number:i], color=colors[int(current_label)])
            current_label = label[i]
            start_number = i

    #plt.plot(x, base, color="green")
    plt.title('Harm vs probability of disease (series assumption)')
    plt.xlabel('probability of disease')
    plt.ylabel('harm')
    plt.legend(loc='best')
    plt.legend(handles=color_patches, title="Color Meaning", loc='upper right')
    plt.grid(True)
    plt.show()


def main3():

    """args:
    hist, fineness, pos_givn_pos, neg_givn_neg, test_cost, risk, treat_cost, treat_fail_rate, treat_fail_risk, treat_req_thresh

    """

    base = numpy.zeros(FINENESS)
    for i in range(FINENESS):
        base[i] = FINENESS

    tests = []
    tests.append(MedicalTest(0.65, 0.65, 0.50))
    #tests.append(MedicalTest(0.9999, 0.9999, 8))
    #tests.append(MedicalTest(0.98, 0.98, 6))
    #tests.append(MedicalTest(0.6, 0.6, 0.5))


    tr = Treatment(30, 0.1, 100, -1)

    #base, final_round, label = find_curve_multiple(base, 1000, FINENESS, tests, 100, tr)
    #scenario = health.SingleTest(100, tr, tests)
    scenario = health.RepeatTest(100, tr, tests) # repeat

    #base, label = scenario.calculate( FINENESS)
    base1, _, label1 = scenario.calculate(1 + 0, FINENESS) # repeat
    base2, _, label2 = scenario.calculate(1 + 1, FINENESS) # repeat
    base3, _, label3 = scenario.calculate(1 + 5, FINENESS) # repeat
    base4, _, label4 = scenario.calculate(1 + 20, FINENESS) # repeat
    base5, _, label5 = scenario.calculate(1 + 100, FINENESS) # repeat

    things = [base1, base2, base3, base4, base5]
    labels = [label1, label2, label3, label4, label5]

    current = label1[0]

    #for i in range(FINENESS):
    #    if label[i] == current:
    #        continue
    #    else:
    #        print("switching from " + str(current) + " to " + str(label[i]) + " at " + str(i/(1-FINENESS)))
    #        current = label[i]

    x = list(range(FINENESS))

    for i in range(len(x)):
        x[i] /= (FINENESS - 1)

    plt.figure()

    colors = ["red", "blue", "green", "purple", "orange", "pink"]
    labs = ["Risk", "Treat", "One Test", "Five Tests", "Twenty Tests"]
    #print("TYPE: " + str(type(current_label)) + "VAL: " + str(current_label))
    for ik in range(len(things)-1):
        current_label = labels[ik][0]
        start_number = 0
        for i in range(1, len(x)):
            if labels[ik][i] != current_label or i == len(x) - 1:
                if ik == 0 or current_label > 1:
                    if current_label == 0:
                        c = 0
                    elif current_label == 1:
                        c = 1
                    else:
                        c = 2 + ik - 1
                    plt.plot(x[start_number:i], things[ik][start_number:i], color=colors[c], label=labs[c])
                current_label = labels[ik][i]
                start_number = i

    color_meanings = {
    'red': 'Explanation for label 0',
    'blue': 'Explanation for label 1',
    'green': 'Explanation for label 2',
    }

    color_patches = [Patch(facecolor=colors[i], label=explanation) for i, (color, explanation) in enumerate(color_meanings.items())]


    #plt.plot(x, base, color="green")
    plt.title('Harm vs probability of disease')
    plt.xlabel('Probability of disease')
    plt.ylabel('Harm')
    plt.legend(handles=color_patches, title="Color Meaning", loc='upper right')
    plt.legend(loc='best')
    plt.grid(True)
    #plt.text(0.06, 1.5, 'Risk', color='red')
    #plt.text(0.09, 16, 'Test 1', color='green')
    #plt.text(0.29, 26, 'Test 2', color='purple')
    #plt.text(0.64, 32, 'Test 1', color='green')
    #plt.text(0.84, 35.5, 'Treatment', color='blue')
    plt.savefig('finite_tests.pdf')
    plt.show()



def main4():
    """
for cubic
    """


    """args:
    hist, fineness, pos_givn_pos, neg_givn_neg, test_cost, risk, treat_cost, treat_fail_rate, treat_fail_risk, treat_req_thresh

    """

    base = numpy.zeros(FINENESS)
    for i in range(FINENESS):
        base[i] = FINENESS

    tests = []
    #tests.append(MedicalTest(0.9, 0.9, 5))
    #tests.append(MedicalTest(0.9, 0.9, 8))
    #tests.append(MedicalTest(0.98, 0.98, 6))
    tests.append(MedicalTest(0.80, 0.80, 1))


    tr = Treatment(30, 0.1, 100, -1)

    #base, final_round, label = find_curve_multiple(base, 1000, FINENESS, tests, 100, tr)
    #scenario = health.SingleTest(100, tr, tests)
    scenario = health.RepeatTest(100, tr, tests) # repeat

    #base, label = scenario.calculate( FINENESS)
    base, _, label = scenario.calculate_cubic(1 + 1, FINENESS) # repeat

    current = label[0]

    for i in range(FINENESS):
        if label[i] == current:
            continue
        else:
            print("switching from " + str(current) + " to " + str(label[i]) + " at " + str(i/(1-FINENESS)))
            current = label[i]

    x = list(range(FINENESS))

    for i in range(len(x)):
        x[i] /= (FINENESS - 1)

    plt.figure()

    colors = ["red", "blue", "green", "purple", "yellow", "orange"]
    labs = ["Base cubic", "Treat", "Test", "Test 2", "Twenty Tests"]
    seen = set()
    current_label = label[0]
    #print("TYPE: " + str(type(current_label)) + "VAL: " + str(current_label))

    cubic = lambda x: 100*x - 90*x**2 + 30*x**3
    base_cubic = [cubic(i/(FINENESS-1)) for i in range(FINENESS)]
    plt.plot(x, base_cubic, color=colors[0], label=labs[0])
    
    start_number = 0
    for i in range(1, len(x)):
        if label[i] != current_label or i == len(x) - 1:
            print(str(current_label))
            if(current_label != 2):
                current_label = label[i]
                start_number = i
                continue
            if int(current_label) not in seen:
                plt.plot(x[start_number:i], base[start_number:i], color=colors[int(current_label)], label=labs[int(current_label)])
                seen.add(int(current_label))
            else:
                plt.plot(x[start_number:i], base[start_number:i], color=colors[int(current_label)])
            current_label = label[i]
            start_number = i

        color_meanings = {
    'red': 'Explanation for label 0',
    'blue': 'Explanation for label 1',
    'green': 'Explanation for label 2',
    }

    color_patches = [Patch(facecolor=colors[i], label=explanation) for i, (color, explanation) in enumerate(color_meanings.items())]


    #plt.plot(x, base, color="green")
    plt.title('Harm vs probability of disease')
    plt.xlabel('Probability of disease')
    plt.ylabel('Harm')
    plt.legend(loc='best')
    plt.grid(True)
    #plt.text(0.06, 1.5, 'Risk', color='red')
    #plt.text(0.09, 16, 'Test 1', color='green')
    #plt.text(0.29, 26, 'Test 2', color='purple')
    #plt.text(0.64, 32, 'Test 1', color='green')
    #plt.text(0.84, 35.5, 'Treatment', color='blue')
    plt.savefig('cubic.pdf')
    plt.show()



def main5():

    """
        pareto for nonrepeat
    """

    base = numpy.zeros(FINENESS)
    for i in range(FINENESS):
        base[i] = FINENESS

    tests = []
    tests.append(MedicalTest(0.80, 0.70, 1))
    tests.append(MedicalTest(0.70, 0.60, 1))
    #tests.append(MedicalTest(0.9999, 0.9999, 8))
    #tests.append(MedicalTest(0.98, 0.98, 6))
    #tests.append(MedicalTest(0.6, 0.6, 0.5))


    tr = Treatment(30, 0.1, 100, -1)

    #base, final_round, label = find_curve_multiple(base, 1000, FINENESS, tests, 100, tr)
    #scenario = health.SingleTest(100, tr, tests)
    scenario = health.RepeatTest(100, tr, tests) # repeat

    #base, label = scenario.calculate( FINENESS)
    base1, _, label1 = scenario.calculate_restricted(1 + 0, FINENESS, True) # repeat
    base2, _, label2 = scenario.calculate_restricted(1 + 2, FINENESS, True)
    base3, _, label3 = scenario.calculate_restricted(1 + 2, FINENESS, False) # repeat

    things = [base1, base2, base3]
    labels = [label1, label2, label3]

    current = label1[0]

    #for i in range(FINENESS):
    #    if label[i] == current:
    #        continue
    #    else:
    #        print("switching from " + str(current) + " to " + str(label[i]) + " at " + str(i/(1-FINENESS)))
    #        current = label[i]

    x = list(range(FINENESS))

    for i in range(len(x)):
        x[i] /= (FINENESS - 1)

    plt.figure()

    colors = ["red", "blue", "green", "purple", "purple", "pink"]
    labs = ["Risk", "Treat", "Accurate Last", "Accurate First", "Twenty Tests"]
    #print("TYPE: " + str(type(current_label)) + "VAL: " + str(current_label))
    for ik in range(len(things)):
        current_label = labels[ik][0]
        start_number = 0
        for i in range(1, len(x)):
            if labels[ik][i] != current_label or i == len(x) - 1:
                if ik == 0 or current_label > 1:
                    if current_label == 0:
                        c = 0
                    elif current_label == 1:
                        c = 1
                    else:
                        c = 2 + ik - 1
                    #plt.plot(x[start_number:i], things[ik][start_number:i], color=colors[c], label=labs[c])
                current_label = labels[ik][i]
                start_number = i

    plt.plot(x, base2)
    plt.plot(x,base3)

    color_meanings = {
    'red': 'Explanation for label 0',
    'blue': 'Explanation for label 1',
    'green': 'Explanation for label 2',
    }

    color_patches = [Patch(facecolor=colors[i], label=explanation) for i, (color, explanation) in enumerate(color_meanings.items())]


    #plt.plot(x, base, color="green")
    plt.title('Harm vs probability of disease')
    plt.xlabel('Probability of disease')
    plt.ylabel('Harm')
    plt.legend(handles=color_patches, title="Color Meaning", loc='upper right')
    plt.legend(loc='best')
    plt.grid(True)
    #plt.text(0.06, 1.5, 'Risk', color='red')
    #plt.text(0.09, 16, 'Test 1', color='green')
    #plt.text(0.29, 26, 'Test 2', color='purple')
    #plt.text(0.64, 32, 'Test 1', color='green')
    #plt.text(0.84, 35.5, 'Treatment', color='blue')
    plt.show()



def main6():

    """args:
    hist, fineness, pos_givn_pos, neg_givn_neg, test_cost, risk, treat_cost, treat_fail_rate, treat_fail_risk, treat_req_thresh

    """

    base = numpy.zeros(FINENESS)
    for i in range(FINENESS):
        base[i] = FINENESS

    tests = []
    

    tests.append(MedicalTest(0.65, 0.65, 1))
    #tests.append(MedicalTest(0.99, 0.99, 10))


    

    tests.append(MedicalTest(0.99, 0.99, 10))
    #tests.append(MedicalTest(0.80, 0.70, 3))
    #tests.append(MedicalTest(0.9, 0.9, 8))
    


    tr = Treatment(30, 0.1, 100, -1)

    #base, final_round, label = find_curve_multiple(base, 1000, FINENESS, tests, 100, tr)
    #scenario = health.SingleTest(100, tr, tests)
    scenario = health.RepeatTest(100, tr, tests) # repeat



    #base, label = scenario.calculate( FINENESS)
    base, _, label = scenario.calculate(1 + 200, FINENESS) # repeat

    tests.pop(1)

    scenario2 = health.SingleTest(100, tr, tests)
    base2, label2 = scenario2.calculate(FINENESS)

    current = label[0]

    for i in range(FINENESS):
        if label[i] == current:
            continue
        else:
            print("switching from " + str(current) + " to " + str(label[i]) + " at " + str(i/(FINENESS-1)))
            current = label[i]

    x = list(range(FINENESS))

    for i in range(len(x)):
        x[i] /= (FINENESS - 1)

    #for i in range(FINENESS):
    #    if label[i] == 3:
    #        label[i] = 2

    plt.figure()

    colors = ["red", "blue", "green", "purple", "orange", "yellow"]
    labs = ["Risk", "Treat", "Test", "Test 2", "Test 3"]
    seen = set()
    current_label = label[0]
    #print("TYPE: " + str(type(current_label)) + "VAL: " + str(current_label))
    start_number = 0
    for i in range(1, len(x)):
        if label[i] != current_label or i == len(x) - 1:
            print(str(current_label))
            if int(current_label) not in seen:
                plt.plot(x[start_number:i], base[start_number:i], color=colors[int(current_label)], label=labs[int(current_label)])
                seen.add(int(current_label))
            else:
                plt.plot(x[start_number:i], base[start_number:i], color=colors[int(current_label)])
            current_label = label[i]
            start_number = i

        color_meanings = {
    'red': 'Explanation for label 0',
    'blue': 'Explanation for label 1',
    'green': 'Explanation for label 2',
    }

    color_patches = [Patch(facecolor=colors[i], label=explanation) for i, (color, explanation) in enumerate(color_meanings.items())]


    plt.plot(x, base2)

    #plt.plot(x, base, color="green")
    plt.title('Expected harm vs probability of disease')
    plt.xlabel('Probability of disease ($\\gamma$)')
    plt.ylabel('Expected Harm')
    plt.legend(loc='best')
    plt.grid(True)
    #plt.text(0.06, 1.5, 'Risk', color='red')
    #plt.text(0.09, 16, 'Test 1', color='green')
    #plt.text(0.29, 26, 'Test 2', color='purple')
    #plt.text(0.64, 32, 'Test 1', color='green')
    #plt.text(0.84, 35.5, 'Treatment', color='blue')
    plt.savefig('Testing_2.pdf')
    plt.show()



def main7():
    risk = RISK
    FINENESS = 10000
    tr = Treatment(30, 0.1, 100, -1)
    tests = []
    tests.append(MedicalTest(0.65, 0.65, 2))
    tests.append(MedicalTest(0.65, 0.65, 1))
    tests.append(MedicalTest(0.85, 0.85, 10))
    scenario = health.SingleTest(risk, tr, tests)
    curve, label = scenario.calculate(FINENESS)

    scenario2 = health.BelievePositive(risk, tr, tests)
    curve2 = scenario2.calculate(FINENESS)

    scenario3 = health.BelieveNegative(risk, tr, tests)
    curve3 = scenario3.calculate(FINENESS)

    x = [i/(FINENESS-1) for i in range(FINENESS)]
    plt.plot(x, curve)
    plt.plot(x, curve2)
    plt.plot(x, curve3)
    plt.title('Expected harm vs probability of disease')
    plt.xlabel('Probability of disease ($\\gamma$)')
    plt.ylabel('Expected Harm')
    plt.legend(loc='best')
    plt.grid(True)
    #plt.savefig('Testing_bpos.pdf')
    plt.show()


def main8():
    # test new plot func
    #print([1, 3, 5] == None)
    #print("LOL")
    risk = 100
    tr = Treatment(30, 0.1, 100, -1)
    max_rounds = 200
    tests = []
    #tests.append(MedicalTest(0.65, 0.65, 0.5))
    #tests.append(MedicalTest(0.65, 0.65, 0.5))
    tests.append(MedicalTest(0.9, 0.9, 6))

    scenario = health.SingleTest(risk, tr, tests)
    #scenario = health.RepeatTestTest(risk, tr, tests) # repeat

    base, labels = scenario.calculate( FINENESS)
    #base, _, label = scenario.calculate(1 + 200, FINENESS) # repeat

    x = [i/(FINENESS-1) for i in range(FINENESS)]
    descs = {}
    descs[0] = "Risk"
    descs[1] = "Treatment"
    descs[2] = "Test1"
    descs[3] = "Test2"
    descs[4] = "Test3"
    colors = {}
    colors[0] = "red"
    colors[1] = "blue"
    colors[2] = "green"
    colors[3] = "purple"
    colors[4] = "yellow"
    plt.figure()
    plot_curve2(x, base, labels=labels, colors=colors, descs=descs)
    plt.title('Expected harm vs probability of disease')
    plt.xlabel('Probability of disease ($\\gamma$)')
    plt.ylabel('Expected Harm')
    plt.legend(loc='best')
    plt.grid(True)
    #plt.savefig('Testing_bpos.pdf')
    plt.show()





if __name__ == "__main__":
    #print("hell")
    main()
    

