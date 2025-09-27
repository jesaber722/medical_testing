from itertools import combinations
from itertools import permutations
import healthcheck
import healthcare
import numpy
import random

def ats(arr):
    # Convert each element of the array to a string and join them together
    return ''.join(str(bit) for bit in arr)

def generate_combinations(n, k):
    if k > n:
        return []

    combinations_list = []
    for indices in combinations(range(n), k):
        arr = [0] * n
        for idx in indices:
            arr[idx] = 1
        combinations_list.append(arr)
    
    return combinations_list

class RepeatTest:
    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests

    def calculate(self, max_iters, fineness):
        tests = self.tests
        treatment = self.treatment
        risk = self.risk
        base = numpy.zeros(fineness)
        label = numpy.zeros(fineness)
        final_round = 0

        BIG = 999999999999999999999999999999999
        for i in range(len(base)):
            base[i] = BIG

        for j in range(max_iters):
            print("ROUND " + str(j))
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
                    test_again_payoff = (test_pos)*base[new_pos_ind] + ((1-test_pos))*base[new_neg_ind] + tests[k].cost
                    if test_again_payoff < min_so_far:
                        min_so_far = test_again_payoff
                        best_test_no = k
                if prob < treatment.requirement:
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
                if base[j] != next[j]:
                    progress = True
                    break
            if not progress:
                print("FINAL" + str(j))
                break
            base = next
        return base, final_round, label
    

    def calculate_cubic(self, max_iters, fineness):
        tests = self.tests
        treatment = self.treatment
        risk = self.risk
        base = numpy.zeros(fineness)
        label = numpy.zeros(fineness)
        final_round = 0
        cubic = lambda x: 100*x - 90*(x**2) + 30*(x**3) # hard-coded for now
        memorized = [cubic(i/(fineness-1)) for i in range(fineness)]

        BIG = 999999999999999999999999999999999
        for i in range(len(base)):
            base[i] = BIG

        for j in range(max_iters):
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
                    test_again_payoff = (test_pos)*base[new_pos_ind] + ((1-test_pos))*base[new_neg_ind] + tests[k].cost
                    if test_again_payoff < min_so_far:
                        min_so_far = test_again_payoff
                        best_test_no = k
                if memorized[i] < min_so_far:
                    next[i] = memorized[i]
                    label[i] = 0
                else:
                    next[i] = min_so_far
                    label[i] = 2 + best_test_no
                    """
                if prob < treatment.requirement:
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
                            """
            progress = False
            for j in range(fineness):
                if base[j] != next[j]:
                    progress = True
                    break
            if not progress:
                print("FINAL" + str(j))
                break
            base = next
        return base, final_round, label
    

    def calculate_progressive(self, max_iters, fineness, multiplier):
        tests = self.tests
        treatment = self.treatment
        risk = self.risk
        base = numpy.zeros(fineness)
        label = numpy.zeros(fineness)
        final_round = 0

        BIG = 999999999999999999999999999999999999999999999999999999999999999999999999999999999999999
        for i in range(len(base)):
            base[i] = BIG

        for j in range(max_iters):
            print(str(j))
            next = numpy.zeros(fineness)
            for i in range(fineness):
                prob = i/(fineness-1)
                min_so_far = -1
                best_test_no = -3
                for k in range(len(tests)):
                    if j == 0: # final round must be only risk/treatment
                        continue
                    new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                    new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                    new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                    new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                    test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                    test_again_payoff = (test_pos)*base[new_pos_ind] + ((1-test_pos))*base[new_neg_ind] + tests[k].cost
                    if test_again_payoff < min_so_far or min_so_far == -1:
                        min_so_far = test_again_payoff
                        best_test_no = k
                if prob < treatment.requirement:
                    if risk*prob*(multiplier**(max_iters - j - 1)) < min_so_far or min_so_far == -1:
                        #print("1")
                        next[i] = risk*prob*(multiplier**(max_iters - j - 1))
                        label[i] = 0
                    else:
                        #print("2")
                        next[i] = min_so_far
                        label[i] = 2 + best_test_no
                else:
                    if risk*prob < treatment.failure_rate*(prob*treatment.risk)  + treatment.cost:
                        if risk*prob*(multiplier**(max_iters - j - 1)) < min_so_far or min_so_far == -1:
                            #print("3")
                            next[i] = risk*prob*(multiplier**(max_iters - j - 1))
                            label[i] = 0
                        else:
                            #print("4")
                            next[i] = min_so_far
                            label[i] = 2 + best_test_no
                    else:
                        if (treatment.failure_rate*(prob*treatment.risk)  + treatment.cost)*(multiplier**(max_iters - j - 1)) < min_so_far or min_so_far == -1:
                            #print("5")
                            next[i] = (treatment.failure_rate*(prob*treatment.risk) + treatment.cost)*(multiplier**(max_iters - j - 1))
                            label[i] = 1
                        else:
                            #print("6")
                            next[i] = min_so_far
                            label[i] = 2 + best_test_no
            base = next
        return base, final_round, label
    
    def calculate_restricted(self, max_iters, fineness, first_first):
        tests = self.tests
        treatment = self.treatment
        risk = self.risk
        base = numpy.zeros(fineness)
        label = numpy.zeros(fineness)
        final_round = 0

        BIG = 999999999999999999999999999999999
        for i in range(len(base)):
            base[i] = BIG

        for j in range(max_iters):
            print(str(j))
            next = numpy.zeros(fineness)
            for i in range(fineness):
                prob = i/(fineness-1)
                min_so_far = 99999999999999999999999999999999999999999999999999999
                best_test_no = -3
                for k in range(len(tests)):
                    if first_first:
                        if j == 0 and k != 0:
                            continue
                        if j == 1 and k != 1:
                            continue
                    else:
                        if j == 0 and k != 1:
                            continue
                        if j == 1 and k != 0:
                            continue
                    new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                    new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                    new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                    new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                    test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                    test_again_payoff = (test_pos)*base[new_pos_ind] + ((1-test_pos))*base[new_neg_ind] + tests[k].cost
                    if test_again_payoff < min_so_far:
                        min_so_far = test_again_payoff
                        best_test_no = k
                if prob < treatment.requirement:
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
                if base[j] != next[j]:
                    progress = True
                    break
            if not progress:
                print("FINAL" + str(j))
                break
            base = next
        return base, final_round, label


def calculate_save_graphs(self, max_iters, fineness, saves):
        tests = self.tests
        treatment = self.treatment
        risk = self.risk
        base = numpy.zeros(fineness)
        label = numpy.zeros(fineness)
        final_round = 0

        BIG = 9999999999999999999999999999999999
        for i in range(len(base)):
            base[i] = BIG

        for j in range(max_iters):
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
                    test_again_payoff = (test_pos)*base[new_pos_ind] + ((1-test_pos))*base[new_neg_ind] + tests[k].cost
                    if test_again_payoff < min_so_far:
                        min_so_far = test_again_payoff
                        best_test_no = k
                if prob < treatment.requirement:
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
                if base[j] != next[j]:
                    progress = True
                    break
            if not progress:
                print("FINAL" + str(j))
                break
            base = next
        return base, final_round, label





class SingleTest:
    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests
        self.table = {}
        self.lab_table = {}

    def solve(self, comb):
        roundOffErrorMargin = 0.01
        tests = self.tests
        treatment = self.treatment
        risk = self.risk
        fineness = self.fineness
        next = numpy.zeros(fineness)
        label = numpy.zeros(fineness)
        BIG = 999999999999999999999999999999999999999
        for i in range(len(next)):
            next[i] = BIG
        
        for i in range(fineness):
            prob = i/(fineness-1)
            min_so_far = 99999999999999999999999999999999999999999999999999999
            best_test_no = -3
            for k in range(len(tests)):
                if comb[k] == 1:
                    continue
                ref_comb = [0] * len(comb)
                for j in range(len(comb)):
                    ref_comb[j] = comb[j]
                    if j == k:
                        ref_comb[j] = 1
                base = self.table[ats(ref_comb)]
                new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                test_again_payoff = (test_pos)*base[new_pos_ind] + ((1-test_pos))*base[new_neg_ind] + tests[k].cost
                if test_again_payoff < min_so_far - roundOffErrorMargin:
                    min_so_far = test_again_payoff
                    best_test_no = k
            if prob < treatment.requirement:
                if risk*prob < min_so_far - roundOffErrorMargin:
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
        self.table[ats(comb)] = next
        self.lab_table[ats(comb)] = label
        

    def calculate(self, fineness):
        self.fineness = fineness
        for i in range(len(self.tests), -1, -1):
            combs = generate_combinations(len(self.tests), i)
            for comb in combs:
                self.solve( comb)
        return self.table[ats([0] * len(self.tests))], self.lab_table[ats([0]* len(self.tests))]
        



class BelievePositive:
    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests

    def calculate(self, fineness):
        treatment = self.treatment
        curve = [0, self.risk]
        for test in self.tests[::-1]:
            curve = healthcheck.choice_curve(curve, [self.treatment.cost, self.treatment.risk*self.treatment.failure_rate], test.pos_givn_pos, test.neg_givn_neg, test.cost)
        
        self.curve = curve
        ret = [i/(fineness-1)*curve[1]+curve[0] for i in range(fineness)]
        return ret
    

class BelieveNegative:
    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests

    def calculate(self, fineness):
        treatment = self.treatment
        curve = [self.treatment.cost, self.treatment.risk*self.treatment.failure_rate]
        for test in self.tests[::-1]:
            curve = healthcheck.choice_curve([0, self.risk], curve, test.pos_givn_pos, test.neg_givn_neg, test.cost)
        
        self.curve = curve
        ret = [i/(fineness-1)*curve[1]+curve[0] for i in range(fineness)]
        return ret



        #for i in range(fineness):
            #new_prob_if_pos = i/(fineness-1)
            #cum_prob = 1
            #for test in self.tests:
            #    pass
                #cum_prob *= new_prob_if_pos*test.pos_givn_pos + new_prob_if_neg
        
            
            





class BelievePositiveSimulation:

    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests




    def simulate(self, initial_prob, verbose=False):
        #fineness = self.fineness
        prob = initial_prob
        tests = self.tests
        cum_cost = 0
        tests_used = 0
        received_positive = False
        if verbose:
            print("Patient begins")
        while True:
            #index = int((fineness-1)*prob+0.5)
            #prob = index/(fineness - 1) # readjust
            if verbose:
                print("Current probability: " + str(prob))
            
            if received_positive:

                if verbose:
                    print("Seeking treatment")
                cum_cost += self.treatment.cost
                if random.random() < prob and random.random() < self.treatment.failure_rate:
                    if verbose:
                        print("Treatment failed, and has the disease!")
                    cum_cost += self.treatment.risk
                return cum_cost
            
            if tests_used < len(tests):
                k = tests_used
                tests_used += 1
                if verbose:
                    print("Taking test "+ str(k) + " ... ", end="")
                new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                #new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                #new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                cum_cost += self.tests[k].cost
                if random.random() < test_pos:
                    if verbose:
                        print("Positive!")
                    prob = new_prob_if_pos
                    received_positive = True
                else:
                    if verbose:
                        print("Negative!")
                    prob = new_prob_if_neg
            else:
                # risk
                if verbose:
                    print("Risking it")
                if random.random() < prob:
                    if verbose:
                        print("Has the disease!")
                    cum_cost += self.risk
                return cum_cost




class BelieveNegativeSimulation:

    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests


    #def set_fineness(self, fineness=10000):
    #    self.fineness = fineness


    def simulate(self, initial_prob, verbose=False):
        #fineness = self.fineness
        prob = initial_prob
        tests = self.tests
        cum_cost = 0
        tests_used = 0
        received_negative = False
        if verbose:
            print("Patient begins")
        while True:
            #index = int((fineness-1)*prob+0.5)
            #prob = index/(fineness - 1) # readjust
            if verbose:
                print("Current probability: " + str(prob))
            
            if received_negative:


                # risk
                if verbose:
                    print("Risking it")
                if random.random() < prob:
                    if verbose:
                        print("Has the disease!")
                    cum_cost += self.risk
                return cum_cost
            
            if tests_used < len(tests):
                k = tests_used
                tests_used += 1
                if verbose:
                    print("Taking test "+ str(k) + " ... ", end="")
                new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                #new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                #new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                cum_cost += self.tests[k].cost
                if random.random() < test_pos:
                    if verbose:
                        print("Positive!")
                    prob = new_prob_if_pos
                else:
                    if verbose:
                        print("Negative!")
                    received_negative = True
                    prob = new_prob_if_neg
            else:
                if verbose:
                    print("Seeking treatment")
                cum_cost += self.treatment.cost
                if random.random() < prob and random.random() < self.treatment.failure_rate:
                    if verbose:
                        print("Treatment failed, and has the disease!")
                    cum_cost += self.treatment.risk
                return cum_cost





class SmartSimulation:
    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests
        self.singTest = SingleTest(risk, treatment, tests)
    

    def calculate(self, fineness):
        self.fineness = fineness
        self.singTest.calculate(fineness)
    

    def simulate(self, initial_prob, verbose=False):
        fineness = self.fineness
        comb = [0] * len(self.tests)
        prob = initial_prob
        tests = self.tests
        cum_cost = 0
        if verbose:
            print("Patient begins")
        while(True):
            index = int((fineness-1)*prob+0.5)
            prob = index/(fineness - 1) # readjust probability to match the index
            if verbose:
                print("Current probability: " + str(prob))
            label = self.singTest.lab_table[ats(comb)][index]
            if label == 0:
                if verbose:
                    print("Risking it")
                if random.random() < prob:
                    if verbose:
                        print("Has the disease!")
                    cum_cost += self.risk
                return cum_cost
            elif label == 1:
                if verbose:
                    print("Seeking treatment")
                cum_cost += self.treatment.cost
                if random.random() < prob and random.random() < self.treatment.failure_rate:
                    if verbose:
                        print("Treatment failed, and has the disease!")
                    cum_cost += self.treatment.risk
                return cum_cost
            else:
                #print("K: " + str(label - 2))
                k = int(label - 2)

                if verbose:
                    print("Taking test "+ str(k) + " ... ", end="")
                new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                cum_cost += self.tests[k].cost
                comb[k] = 1
                if random.random() < test_pos:
                    if verbose:
                        print("Positive!")
                    prob = new_prob_if_pos
                else:
                    if verbose:
                        print("Negative!")
                    prob = new_prob_if_neg



class ThreshSimulation:
    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests

    def set_lb(self, lb):
        self.lb = lb
    
    def set_ub(self, ub):
        self.ub = ub
    

    def basic_lb_ub(self):
        self.lb = healthcheck.find_intersection([0, self.risk], [self.treatment.cost, self.treatment.risk*self.treatment.failure_rate])
        self.ub = self.lb
        for test in self.tests:
            pass
            test_curve = healthcheck.choice_curve([0, self.risk], [self.treatment.cost, self.treatment.risk*self.treatment.failure_rate], test.pos_givn_pos, test.neg_givn_neg, test.cost)
            #print(f"test_curve is {test_curve}")
            tlb = healthcheck.find_intersection([0, self.risk], test_curve)
            #print(f"tlb is {tlb}")
            tub = healthcheck.find_intersection([self.treatment.cost, self.treatment.risk*self.treatment.failure_rate], test_curve)
            #print(f"tub is {tub}")
            if tlb < self.lb:
                self.lb = tlb
            if tub > self.ub:
                self.ub = tub

    def simulate(self, initial_prob, verbose=False, believed_prob=-1):
        lb = self.lb
        ub = self.ub
        if believed_prob > 0 and believed_prob < 1:
            shift = find_shift(initial_prob, believed_prob)
        #fineness = self.fineness
        prob = initial_prob
        tests = self.tests
        cum_cost = 0
        tests_used = 0
        risk = False
        treat = False
        if verbose:
            print("Patient begins")
        while True:
            #index = int((fineness - 1)*prob+0.5)
            #prob = index/(fineness - 1) # readjust
            if verbose:
                print("Current probability: " + str(prob))
            if believed_prob == -1:
                decision_prob = prob
            else:
                decision_prob = apply_shift(prob, shift)
                if verbose:
                    print("Believed probability: " + str(decision_prob))

            #if verbose and believed_prob != -1:
            #    print("Current believed probability: " + str())

            if decision_prob < lb:
                risk = True
            if decision_prob > ub:
                treat = True
            if tests_used == len(tests):
                intersection_probability = healthcheck.find_intersection([0, self.risk], [self.treatment.cost, self.treatment.risk*self.treatment.failure_rate])
                if decision_prob < intersection_probability:
                    risk = True
                else:
                    treat = True
            if risk:
                # risk
                if verbose:
                    print("Risking it")
                if random.random() < prob:
                    if verbose:
                        print("Has the disease!")
                    cum_cost += self.risk
                return cum_cost
            if treat:
                if verbose:
                    print("Seeking treatment")
                cum_cost += self.treatment.cost
                if random.random() < prob and random.random() < self.treatment.failure_rate:
                    if verbose:
                        print("Treatment failed, and has the disease!")
                    cum_cost += self.treatment.risk
                return cum_cost
            if tests_used < len(tests):
                k = tests_used
                tests_used += 1
                if verbose:
                    print("Taking test "+ str(k) + " ... ", end="")
                new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                #new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                #new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                cum_cost += self.tests[k].cost
                if random.random() < test_pos:
                    if verbose:
                        print("Positive!")
                    prob = new_prob_if_pos
                    #received_positive = True
                else:
                    if verbose:
                        print("Negative!")
                    prob = new_prob_if_neg



class FastSingleTest:
    def __init__(self, risk, treatment, tests):
        self.risk = risk
        self.treatment = treatment
        self.tests = tests



    def solve2(self):
        tests = self.tests
        options = {((0, self.risk), frozenset({}), 0), ((self.treatment.cost, self.treatment.risk*self.treatment.failure_rate), frozenset({}), 1)}
        
        update_made = True
        while update_made:
            update_made = False
            for i in range(len(self.tests)):
                new_opts = []
                for opt1 in options:
                    for opt2 in options:
                        if i in opt1[1] or i in opt2[1]:
                            continue
                        if opt1[0][1] <= opt2[0][1]:
                            continue
                        if opt1[0][0] >= opt2[0][0]:
                            continue
                        option_proper = tuple(healthcheck.choice_curve(opt1[0], opt2[0], tests[i].pos_givn_pos, tests[i].neg_givn_neg, tests[i].cost))
                        tests_used = set()
                        for t in range(len(tests)):
                            if t in opt1[1] or t in opt2[1] or t == i:
                                tests_used.add(t)
                        tests_used = frozenset(tests_used)
                        option = (option_proper, tests_used, i + 2)
                        new_opts.append(option)
                for option in new_opts:
                    if option not in options:
                        options.add(option)
                        update_made = True
        
        #print("OPTIONS: ")
        #print(options)
        ret = {}
        for option in options:
            if option[1] not in ret:
                if option[1] != frozenset():
                    #ret[option[1]] = [((0, self.risk), 0), ((self.treatment.cost, self.treatment.risk*self.treatment.failure_rate), 1)]
                    ret[option[1]] = []
                else:
                    ret[option[1]] = []
                ret[option[1]].append((option[0], option[2]))
            else:
                ret[option[1]].append((option[0], option[2]))
        self.options = ret



    def solve(self):
        tests = self.tests
        options = [[[0, self.risk], []], [[self.treatment.cost, self.treatment.risk*self.treatment.failure_rate], []]]
        intersections = []
        intersections.append(0)
        intersections.append(healthcheck.find_intersection(options[0][0], options[1][0]))
        intersections.append(1)
        update_made = True
        while update_made:
            update_made = False
            for i in range(len(self.tests)):
                for j in range(len(options)):
                    for k in range(j+1, len(options)):
                        if i in options[j][1] or i in options[k][1]:
                            continue
                        option_proper = healthcheck.choice_curve(options[j][0], options[k][0], tests[i].pos_givn_pos, tests[i].neg_givn_neg, tests[i].cost)
                        #print("optprop"+str(option_proper))
                        tests_used = []
                        for t in range(len(tests)):
                            if t in options[j][1] or t in options[k][1] or t == i:
                                tests_used.append(t)
       
                        
                        lower_is_vertex = None
                        lower_option_no = -1
                        upper_option_no = -1
                        # find where the two intersections are
                        for o in range(len(options)):
                            lower_optimal_bound = intersections[o]
                            upper_optimal_bound = intersections[o+1]

                            if option_proper[1] == options[o][0][1]: # same slope check
                                continue
                            intersec = healthcheck.find_intersection(option_proper, options[o][0])
                            if lower_optimal_bound <= intersec and intersec < upper_optimal_bound:
                                new_intersections.append(intersec)
                                if lower_option_no == -1:
                                    if lower_optimal_bound == intersec:
                                        lower_is_vertex = True
                                    else:
                                        lower_is_vertex = False
                                    lower_option_no = o
                                elif upper_option_no == -1:
                                    upper_option_no = o
                                else:
                                    exit()
                        if upper_option_no == -1:
                            continue
                        if lower_option_no == -1:
                            exit()
                        if len(new_intersections) != 2:
                            exit()
                        update_made = True
                        if lower_is_vertex:
                            intersections = intersections[:lower_option_no] + new_intersections + intersections[upper_option_no+1:]
                            options = options[:lower_option_no] + [[option_proper, tests_used]] + options[upper_option_no:]
                        else:
                            intersections = intersections[:lower_option_no+1] + new_intersections + intersections[upper_option_no+1:]
                            options = options[:lower_option_no+1] + [[option_proper, tests_used]] +options[upper_option_no:]   
        self.options = options
        self.intersections = intersections

    def simulate(self, initial_prob, verbose=False, believed_prob=-1):
        """
        believed_prob is the probability used for making decisions, while initial_prob is
        their actual probability of having the disease.
        """
        #fineness = self.fineness
        if 0 < believed_prob and believed_prob < 1:
            shift = find_shift(initial_prob, believed_prob)
        comb = [0] * len(self.tests)
        prob = initial_prob
        tests = self.tests
        cum_cost = 0
        if verbose:
            print("Patient begins")
        while(True):
            #index = int((fineness-1)*prob+0.5)
            #prob = index/(fineness - 1) # readjust probability to match the index
            if verbose:
                print("Current probability: " + str(prob))
            #label = self.singTest.lab_table[ats(comb)][index]
            if believed_prob == -1:
                decision_prob = prob
            else:
                decision_prob = apply_shift(prob, shift)
                if verbose:
                    print("Believed probability: " + str(decision_prob))
            best_payoff = 99999999999999999999999999999999
            label = -1
            for key in self.options:
                unusable = False
                for i in range(len(comb)):
                    if comb[i] == 1:
                        if i in key:
                            unusable = True
                            break
                if unusable:
                    continue
                for option in self.options[key]:
                    if option[0][0] + decision_prob*option[0][1] < best_payoff:
                        label = option[1]
                        best_payoff = option[0][0] + decision_prob*option[0][1]
            if label == 0:
                if verbose:
                    print("Risking it")
                if random.random() < prob:
                    if verbose:
                        print("Has the disease!")
                    cum_cost += self.risk
                return cum_cost
            elif label == 1:
                if verbose:
                    print("Seeking treatment")
                cum_cost += self.treatment.cost
                if random.random() < prob and random.random() < self.treatment.failure_rate:
                    if verbose:
                        print("Treatment failed, and has the disease!")
                    cum_cost += self.treatment.risk
                return cum_cost
            else:
                #print("K: " + str(label - 2))
                k = int(label - 2)

                if verbose:
                    print("Taking test "+ str(k) + " ... ", end="")
                new_prob_if_pos = tests[k].pos_givn_pos*prob/((tests[k].pos_givn_pos*prob)+(1-tests[k].neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-tests[k].pos_givn_pos)*prob/(((1-tests[k].pos_givn_pos)*prob)+tests[k].neg_givn_neg*(1-prob))
                #new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                #new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*tests[k].pos_givn_pos + (1-prob)*(1-tests[k].neg_givn_neg)
                cum_cost += self.tests[k].cost
                comb[k] = 1
                if random.random() < test_pos:
                    if verbose:
                        print("Positive!")
                    prob = new_prob_if_pos
                else:
                    if verbose:
                        print("Negative!")
                    prob = new_prob_if_neg

                    
class OptionTest:
    
    def __init__(self, risk, treatment, decision_tree):
        self.risk = risk
        self.treatment = treatment
        self.decision_tree = decision_tree
    
    def simulate(self, initial_prob, verbose=False, believed_prob=-1):
       #fineness = self.fineness
        prob = initial_prob
        #tests = self.tests
        cum_cost = 0
        #tests_used = 0
        #received_positive = False
        next = self.decision_tree
        if verbose:
            print("Patient begins")
        while True:
            #index = int((fineness-1)*prob+0.5)
            #prob = index/(fineness - 1) # readjust
            
            if verbose:
                print("Current probability: " + str(prob))
            
 
            if next == "R":
                # risk
                if verbose:
                    print("Risking it")
                if random.random() < prob:
                    if verbose:
                        print("Has the disease!")
                    cum_cost += self.risk
                return cum_cost
            elif next == "T":
                if verbose:
                    print("Seeking treatment")
                cum_cost += self.treatment.cost
                if random.random() < prob and random.random() < self.treatment.failure_rate:
                    if verbose:
                        print("Treatment failed, and has the disease!")
                    cum_cost += self.treatment.risk
                return cum_cost
            
            else:
                

                test = next[1]
                printy = (test.pos_givn_pos, test.neg_givn_neg, test.cost)
                if verbose:
                    print("Taking test "+ str(printy) + " ... ", end="")
                new_prob_if_pos = test.pos_givn_pos*prob/((test.pos_givn_pos*prob)+(1-test.neg_givn_neg)*(1-prob))
                new_prob_if_neg = (1-test.pos_givn_pos)*prob/(((1-test.pos_givn_pos)*prob)+test.neg_givn_neg*(1-prob))
                #new_pos_ind = int((fineness-1)*new_prob_if_pos+0.5)
                #new_neg_ind = int((fineness-1)*new_prob_if_neg+0.5)
                test_pos = prob*test.pos_givn_pos + (1-prob)*(1-test.neg_givn_neg)
                cum_cost += test.cost
                if random.random() < test_pos:
                    if verbose:
                        print("Positive!")
                    prob = new_prob_if_pos
                    next = next[2]
                    
                else:
                    if verbose:
                        print("Negative!")
                    prob = new_prob_if_neg
                    next = next[0]

        
def find_best_pos(prob, risk, treatment, tests):
    perms = list(permutations(tests))
    best_order = None
    best_payoff = 9999999999999999999999999999999999999
    for order in perms:
        p = BelievePositive(risk, treatment, order)
        p.calculate(10)
        curve = p.curve
        payoff = curve[0] + curve[1]*prob
        #print(f"payoff {payoff}")
        if payoff < best_payoff:
            best_payoff = payoff
            best_order = order
    return best_order


def get_sublists(lst):
    """
    Returns all non-empty sublists of a given list.
    
    Args:
        lst (list): The input list.
    
    Returns:
        list: A list of all non-empty sublists.
    """
    sublists = []
    for r in range(1, len(lst) + 1):
        sublists.extend(combinations(lst, r))
    return [list(sublist) for sublist in sublists]


def find_best_pos2(prob, risk, treatment, tests):
    best_order = None
    best_payoff = 9999999999999999999999999999999999999
    sublists = get_sublists(tests)
    for sublist in sublists:
        perms = list(permutations(sublist))
        for order in perms:
            p = BelievePositive(risk, treatment, order)
            p.calculate(10)
            curve = p.curve
            payoff = curve[0] + curve[1]*prob
            #print(f"payoff {payoff}")
            if payoff < best_payoff:
                best_payoff = payoff
                best_order = order
    return best_order


def find_best_pos2(prob, risk, treatment, tests):
    best_order = None
    best_payoff = 9999999999999999999999999999999999999
    sublists = get_sublists(tests)
    for sublist in sublists:
        perms = list(permutations(sublist))
        for order in perms:
            p = BelievePositive(risk, treatment, order)
            p.calculate(10)
            curve = p.curve
            payoff = curve[0] + curve[1]*prob
            #print(f"payoff {payoff}")
            if payoff < best_payoff:
                best_payoff = payoff
                best_order = order
    return best_order


def find_best_pos3(prob, risk, treatment, tests):
    best_order = None
    best_payoff = 9999999999999999999999999999999999999
    sublists = get_sublists(tests)

    if prob*risk < treatment.cost + treatment.risk*treatment.failure_rate*prob:
        best_payoff = prob*risk
        best_order="risk"
    else:
        best_payoff = treatment.cost + treatment.risk*treatment.failure_rate*prob
        best_order="treat"
    
    for sublist in sublists:
        perms = list(permutations(sublist))
        for order in perms:
            p = BelievePositive(risk, treatment, order)
            p.calculate(10)
            curve = p.curve
            payoff = curve[0] + curve[1]*prob
            #print(f"payoff {payoff}")
            if payoff < best_payoff:
                best_payoff = payoff
                best_order = order
    return best_order


def find_best_neg(prob, risk, treatment, tests):
    perms = list(permutations(tests))
    best_order = None
    best_payoff = 9999999999999999999999999999999999999
    for order in perms:
        p = BelieveNegative(risk, treatment, order)
        p.calculate(10)
        curve = p.curve
        payoff = curve[0] + curve[1]*prob
        #print(f"payoff {payoff}")
        if payoff < best_payoff:
            best_payoff = payoff
            best_order = order
    return best_order



def find_best_neg2(prob, risk, treatment, tests):
    best_order = None
    best_payoff = 9999999999999999999999999999999999999
    sublists = get_sublists(tests)

    for sublist in sublists:
        perms = list(permutations(sublist))
        for order in perms:
            p = BelieveNegative(risk, treatment, order)
            p.calculate(10)
            curve = p.curve
            payoff = curve[0] + curve[1]*prob
            #print(f"payoff {payoff}")
            if payoff < best_payoff:
                best_payoff = payoff
                best_order = order
    return best_order



def find_best_neg3(prob, risk, treatment, tests):
    best_order = None
    best_payoff = 9999999999999999999999999999999999999
    sublists = get_sublists(tests)

    if prob*risk < treatment.cost + treatment.risk*treatment.failure_rate*prob:
        best_payoff = prob*risk
        best_order="risk"
    else:
        best_payoff = treatment.cost + treatment.risk*treatment.failure_rate*prob
        best_order="treat"
    
    for sublist in sublists:
        perms = list(permutations(sublist))
        for order in perms:
            p = BelieveNegative(risk, treatment, order)
            p.calculate(10)
            curve = p.curve
            payoff = curve[0] + curve[1]*prob
            #print(f"payoff {payoff}")
            if payoff < best_payoff:
                best_payoff = payoff
                best_order = order
    return best_order



def run_simulations(probabilities, strategy, verbose=False, believed_probs=None):
    if believed_probs==None:
        return [strategy.simulate(prob, verbose=verbose) for prob in probabilities]
    else:
        if len(probabilities) != len(believed_probs):
            exit()
        return [strategy.simulate(pair[0], verbose=verbose, believed_prob=pair[1]) for pair in zip(probabilities, believed_probs)]


def logit(n):
    return numpy.log(n/(1-n))

def logit_inv(n):
    return numpy.exp(n)/(numpy.exp(n)+1)


def find_shift(prob1, prob2):
    return logit(prob2) - logit(prob1)

def apply_shift(prob, shift):
    return logit_inv(logit(prob)+shift)


def population_sample(normals, k):
    """
    normal is a list of tuples of the form (mean, stddev, weight)
    """
    #samples = []
    #print("fuck " + str(normals))
    chosen_normal_positions = random.choices(range(len(normals)), k=k, weights=[normal[2] for normal in normals])
    chosen_normals = [normals[i] for i in chosen_normal_positions]
    samples = [(logit_inv(numpy.random.normal(loc=chosen_normal[0], scale=chosen_normal[1])), chosen_normal) for chosen_normal in chosen_normals]
    
    #for _ in range(k):
    #    chosen_normal_position = random.choice(range(len(normals)), weights=[normal[2] for normal in normals])
    #    normal = normals[chosen_normal_position]
    #    samples.append(numpy.random.normal(loc=normal[0], scale=normal[1]))
    #samples = [logit_inv(sample) for sample in samples]
    return samples
    




def smart_sim_test():
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    test = healthcare.MedicalTest(0.80, 0.80, 1)
    test2 = healthcare.MedicalTest(0.6, 0.6, 1.5)
    tests = [test, test, test2]
    sim = SmartSimulation(risk, treatment, tests)
    sim.calculate(10000)
    total = 0
    for i in range(100000):
        c = sim.simulate(i/(100000 - 1), verbose=False)
        total += c
        #print("Total cost: " + str(sim.simulate(0.3, verbose=False)))
    print(total/100000)



def bel_pos_test():
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    test = healthcare.MedicalTest(0.80, 0.80, 1)
    test2 = healthcare.MedicalTest(0.6, 0.6, 1.5)
    tests = [test, test, test2]
    sim = BelievePositiveSimulation(risk, treatment, tests)
    #sim.calculate(10000)
    total = 0
    for i in range(100000):
        c = sim.simulate(i/(100000 - 1), fineness=10000, verbose=False)
        total += c
        #print("Total cost: " + str(sim.simulate(0.2, fineness=10000, verbose=True)))
    print(total/100000)



def bel_neg_test():
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    test = healthcare.MedicalTest(0.80, 0.80, 1)
    test2 = healthcare.MedicalTest(0.6, 0.6, 1.5)
    tests = [test, test, test2]
    sim = BelieveNegativeSimulation(risk, treatment, tests)
    #sim.calculate(10000)
    total = 0
    for i in range(100000):
        c = sim.simulate(i/(100000 - 1), fineness=10000, verbose=False)
        total += c
        #print("Total cost: " + str(sim.simulate(0.2, fineness=10000, verbose=False)))
    print(total/100000)


def samp_test():
    numpy.random.seed(4242)
    random.seed(4242)

    numpy_sample = population_sample([(-5, 1, 1), (5, 1, 1), (-1, 0.0001, 0.5)], 40)
    sample = [float(s[0]) for s in numpy_sample]
    for s in sample:
        print(s)

def samp_test2():
    numpy.random.seed(4242)
    random.seed(4242)
    mean1 = 0.15
    mean2 = 0.45
    mean1 = logit(mean1)
    mean2 = logit(mean2)
    std_dev1 = 0.8
    std_dev2 = 2
    weight1 = 5
    weight2 = 1
    population = 10000
    distrib1 = (mean1, std_dev1, weight1)
    distrib2 = (mean2, std_dev2, weight2)
    normals = [distrib1, distrib2]
    numpy_sample = population_sample([(mean1, std_dev1, weight1), (mean2, std_dev2, weight2)], population)
    samples = [(float(sample[0]), sample[1]) for sample in numpy_sample]
    set1 = [s[0] for s in samples if s[1] == distrib1]
    set2 = [s[0] for s in samples if s[1] == distrib2]
    avg1 = sum(set1)/len(set1)
    avg2 = sum(set2)/len(set2)
    overall_avg = (avg1 * weight1 + avg2 * weight2)/(weight1 + weight2)
    print(f"avg1 {avg1}")
    print(f"avg2 {avg2}")
    #print(str(len(set1) + len(set2)))
    
    #print(numpy_sample[:10])
    #print("samp")
    #print(samples[:10])
    #print("10")
    #print(samples[0][1][0])
    #return
    #for s in samples:
    #    print(s[0])
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    low_cost_test = healthcare.MedicalTest(0.6, 0.6, 1)
    high_cost_test = healthcare.MedicalTest(0.90, 0.90, 5)
    tests = [low_cost_test, low_cost_test, high_cost_test]
    sim = SmartSimulation(risk, treatment, tests)
    sim.calculate(100000)
    simneg = BelieveNegativeSimulation(risk, treatment, tests)
    simpos = BelievePositiveSimulation(risk, treatment, tests)
    simfast = FastSingleTest(risk, treatment, tests)
    simthresh = ThreshSimulation(risk, treatment, tests)
    simthresh.basic_lb_ub()
    simfast.solve2()
    simpos.set_fineness(100000)
    simneg.set_fineness(100000)
    #sim_costs = run_simulations([s[0] for s in samples], sim)
    fast_costs = run_simulations([s[0] for s in samples], simfast)
    pos_costs = run_simulations([s[0] for s in samples], simpos)
    neg_costs = run_simulations([s[0] for s in samples], simneg)
    group_belief = [avg1 if s[1] == distrib1 else avg2 for s in samples]
    avg_belief = [overall_avg for s in samples]
    fast_group_costs = run_simulations([s[0] for s in samples], simfast, believed_probs=group_belief)
    fast_overall_avg_costs = run_simulations([s[0] for s in samples], simfast, believed_probs=avg_belief)
    simthresh_costs = run_simulations([s[0] for s in samples], simthresh)
    thresh_group_costs = run_simulations([s[0] for s in samples], simthresh, believed_probs=group_belief)
    thresh_overall_avg_costs = run_simulations([s[0] for s in samples], simthresh, believed_probs=avg_belief)
    #group_knowledge = [s[0], normals[s[1]] for s in numpy_samples]
    #print(f"group {group_belief[:50]}")
    #print()
    #print(f"overall {avg_belief[:50]}")

    for c in fast_costs:
        pass
        #print(c)
    
    for c in pos_costs:
        pass
        #print(c)
    
    for c in neg_costs:
        pass
        #print(c)

    #print(sum(sim_costs)/len(sim_costs))
    fmean = sum(fast_costs)/len(fast_costs)
    fgmean = sum(fast_group_costs)/len(fast_group_costs)
    fomean = sum(fast_overall_avg_costs)/len(fast_overall_avg_costs)
    posmean = sum(pos_costs)/len(pos_costs)
    negmean = sum(neg_costs)/len(neg_costs)
    threshmean = sum(simthresh_costs)/len(simthresh_costs)
    threshgmean = sum(thresh_group_costs)/len(thresh_group_costs)
    threshomean = sum(thresh_overall_avg_costs)/len(thresh_overall_avg_costs)

    fstddev = (sum([(c - fmean)**2 for c in fast_costs])/len(fast_costs))**(1/2)
    fgstddev = (sum([(c - fgmean)**2 for c in fast_group_costs])/len(fast_group_costs))**(1/2)
    fostddev = (sum([(c - fomean)**2 for c in fast_overall_avg_costs])/len(fast_overall_avg_costs))**(1/2)
    posstddev = (sum([(c - posmean)**2 for c in pos_costs])/len(pos_costs))**(1/2)
    negstddev = (sum([(c - negmean)**2 for c in neg_costs])/len(neg_costs))**(1/2)
    threshstddev = (sum([(c - fmean)**2 for c in simthresh_costs])/len(simthresh_costs))**(1/2)
    threshgstddev = (sum([(c - fmean)**2 for c in thresh_group_costs])/len(thresh_group_costs))**(1/2)
    threshostddev = (sum([(c - fmean)**2 for c in thresh_overall_avg_costs])/len(thresh_overall_avg_costs))**(1/2)

    #print(sum(fast_costs)/len(fast_costs))
    #print(sum(fast_group_costs)/len(fast_group_costs))
    #print(sum(fast_overall_avg_costs)/len(fast_overall_avg_costs))
    #print(sum(pos_costs)/len(pos_costs))
    #print(sum(neg_costs)/len(neg_costs))
    #print(sum(simthresh_costs)/len(simthresh_costs))
    #print(sum(thresh_group_costs)/len(thresh_group_costs))
    #print(sum(thresh_overall_avg_costs)/len(thresh_overall_avg_costs))

    print(f"optimal: {fmean} : {fstddev}")
    print(f"optimal group: {fgmean} : {fgstddev}")
    print(f"optimal overall: {fomean} : {fostddev}")
    print(f"believe positive: {posmean} : {posstddev}")
    print(f"believe negative: {negmean} : {negstddev}")
    print(f"thresh: {threshmean} : {threshstddev}")
    print(f"thresh group: {threshgmean} : {threshgstddev}")
    print(f"thresh overall: {threshomean} : {threshostddev}")



def generate_personal_rt(rmean, rstddev, Tmean, Tstddev, k):
    R = numpy.random.normal(loc=rmean, scale=rstddev, size=k)
    T = numpy.random.normal(loc=Tmean, scale=Tstddev, size=k)
    ret = []
    for i in range(len(R)):
        ret.append((R[i], T[i]))
    return ret





def run_sim2(rt, tests, probs, test_type, k, believed_probs=None, bel_default=False):
    
    if test_type == "thresh":
        thresh_list = []
        for test in tests:
            thresh_list.append(test)
        random.shuffle(thresh_list)
    costs = []
    for i in range(k):
        if i % 10000 == 9999 and True:
            print(i)
        risk = rt[i][0]
        treatment = healthcare.Treatment(rt[i][1], 0.10, risk, -1)
        if test_type == "fast":
            sim = FastSingleTest(risk, treatment, tests)
            sim.solve2()
            if believed_probs == None:
                cost = sim.simulate(probs[i])
            else:
                cost = sim.simulate(probs[i], believed_prob=believed_probs[i])
        elif test_type == "pos":
            if believed_probs == None:
                if bel_default == False:
                    pos_test_order = find_best_pos2(probs[i], risk, treatment, tests)
                else:
                    pos_test_order = find_best_pos3(probs[i], risk, treatment, tests)
            else:
                if bel_default == False:
                    pos_test_order = find_best_pos2(believed_probs[i], risk, treatment, tests)
                else:
                    pos_test_order = find_best_pos3(believed_probs[i], risk, treatment, tests)
            
            if bel_default == True and (pos_test_order == "risk" or pos_test_order == "treat"):
                sim = ThreshSimulation(risk, treatment, tests)
                sim.basic_lb_ub()
                cost = sim.simulate(probs[i])
            else:
                sim = BelievePositiveSimulation(risk, treatment, pos_test_order)
                cost = sim.simulate(probs[i])
        elif test_type == "neg":
            if believed_probs == None:
                if bel_default == False:
                    neg_test_order = find_best_neg2(probs[i], risk, treatment, tests)
                else:
                    neg_test_order = find_best_neg3(probs[i], risk, treatment, tests)
            else:
                if bel_default == False:
                    neg_test_order = find_best_neg2(believed_probs[i], risk, treatment, tests)
                else:
                    neg_test_order = find_best_neg3(believed_probs[i], risk, treatment, tests)

            if bel_default == True and (neg_test_order == "risk" or neg_test_order == "treat"):
                sim = ThreshSimulation(risk, treatment, tests)
                sim.basic_lb_ub()
                cost = sim.simulate(probs[i])
            else:
                sim = BelieveNegativeSimulation(risk, treatment, neg_test_order)
                cost = sim.simulate(probs[i])
        elif test_type == "thresh":
            random.shuffle(thresh_list)
            sim = ThreshSimulation(risk, treatment, thresh_list)
            sim.basic_lb_ub()
            if believed_probs == None:
                cost = sim.simulate(probs[i])
            else:
                cost = sim.simulate(probs[i], believed_prob=believed_probs[i])
        elif test_type == "opt":
            #tvke = (tests[0].pos_givn_pos, tests[0].neg_givn_neg, tests[0].cost)
            sim = OptionTest(risk, treatment, ("R", tests[0], "T"))
            cost = sim.simulate(probs[i])
        costs.append(cost)
    avg = sum(costs)/len(costs)
    stddev = (sum([(cost-avg)**2 for cost in costs])/len(costs))**(1/2)
    return costs, avg, stddev


def samp_test3():
    numpy.random.seed(4242)
    random.seed(4242)
    mean1 = 0.15
    mean2 = 0.45
    mean1 = logit(mean1)
    mean2 = logit(mean2)
    std_dev1 = 0.8
    std_dev2 = 2
    weight1 = 5
    weight2 = 1
    population = 1000000
    distrib1 = (mean1, std_dev1, weight1)
    distrib2 = (mean2, std_dev2, weight2)
    normals = [distrib1, distrib2]
    numpy_sample = population_sample([(mean1, std_dev1, weight1), (mean2, std_dev2, weight2)], population)
    samples = [(float(sample[0]), sample[1]) for sample in numpy_sample]
    set1 = [s[0] for s in samples if s[1] == distrib1]
    set2 = [s[0] for s in samples if s[1] == distrib2]
    avg1 = sum(set1)/len(set1)
    avg2 = sum(set2)/len(set2)
    overall_avg = (avg1 * weight1 + avg2 * weight2)/(weight1 + weight2)
    print(f"avg1 {avg1}")
    print(f"avg2 {avg2}")
    group_belief = [avg1 if s[1] == distrib1 else avg2 for s in samples]
    avg_belief = [overall_avg for s in samples]
    low_cost_test = healthcare.MedicalTest(0.6, 0.6, 0.5)
    high_cost_test = healthcare.MedicalTest(0.90, 0.90, 6)
    tests = [ low_cost_test, low_cost_test, low_cost_test]
    rt = generate_personal_rt(100, 10, 30, 10, population)
    only_test_one = [low_cost_test]
    only_test_two = [low_cost_test]
    probs = [s[0] for s in samples]
    fast = run_sim2(rt, tests, probs, "fast", population)
    print(f"optimal: {fast[1]}: {fast[2]}")
    print("2")
    fastg = run_sim2(rt, tests, probs, "fast", population, believed_probs=group_belief)
    print(f"optimal group: {fastg[1]}: {fastg[2]}")

    print("3")
    fasto = run_sim2(rt, tests, probs, "fast", population, believed_probs=avg_belief)
    print(f"optimal overall: {fasto[1]}: {fasto[2]}")


    print("4")
    pos = run_sim2(rt, tests, probs, "pos", population)
    print("5")
    neg = run_sim2(rt, tests, probs, "neg", population)

    print("6")
    thresh = run_sim2(rt, tests, probs, "thresh", population)
    print("7")
    threshg = run_sim2(rt, tests, probs, "thresh", population, believed_probs=group_belief)
    print("8")
    thresho = run_sim2(rt, tests, probs, "thresh", population, believed_probs=avg_belief)
    
    print("9")
    single1 = run_sim2(rt, only_test_one, probs, "fast", population)
    print("10")
    single1g = run_sim2(rt, only_test_one, probs, "fast", population, believed_probs=group_belief)
    print("11")
    single1o = run_sim2(rt, only_test_one, probs, "fast", population, believed_probs=avg_belief)
    
    print("12")
    single2 = run_sim2(rt, only_test_two, probs, "fast", population)
    print("13")
    single2g = run_sim2(rt, only_test_two, probs, "fast", population, believed_probs=group_belief)
    print("14")
    single2o = run_sim2(rt, only_test_two, probs, "fast", population, believed_probs=avg_belief)

    print(f"optimal: {fast[1]}: {fast[2]}")
    print(f"optimal group: {fastg[1]}: {fastg[2]}")
    print(f"optimal overall: {fasto[1]}: {fasto[2]}")
    print(f"pos: {pos[1]}: {pos[2]}")
    print(f"neg: {neg[1]}: {neg[2]}")
    print(f"thresh: {thresh[1]}: {thresh[2]}")
    print(f"thresh group: {threshg[1]}: {threshg[2]}")
    print(f"thresh overall: {thresho[1]}: {thresho[2]}")
    print(f"single1: {single1[1]}: {single1[2]}")
    print(f"single1 group: {single1g[1]}: {single1g[2]}")
    print(f"single1 overall: {single1o[1]}: {single1o[2]}")
    print(f"single2: {single2[1]}: {single2[2]}")
    print(f"single2 group: {single2g[1]}: {single2g[2]}")
    print(f"single2 overall: {single2o[1]}: {single2o[2]}")


    #print(str(len(set1) + len(set2)))
    
    #print(numpy_sample[:10])
    #print("samp")
    #print(samples[:10])
    #print("10")
    #print(samples[0][1][0])
    #return
    #for s in samples:
    #    print(s[0])




    #print(f"optimal: {fmean} : {fstddev}")
    #print(f"optimal group: {fgmean} : {fgstddev}")
    #print(f"optimal overall: {fomean} : {fostddev}")
    #print(f"believe positive: {posmean} : {posstddev}")
    #print(f"believe negative: {negmean} : {negstddev}")
    #print(f"thresh: {threshmean} : {threshstddev}")
    #print(f"thresh group: {threshgmean} : {threshgstddev}")
    #print(f"thresh overall: {threshomean} : {threshostddev}")




def samp_test4():
    numpy.random.seed(4242)
    random.seed(4242)
    mean1 = 0.15
    mean2 = 0.45
    mean1 = logit(mean1)
    mean2 = logit(mean2)
    std_dev1 = 0.8
    std_dev2 = 2
    weight1 = 5
    weight2 = 1
    population = 1000000
    distrib1 = (mean1, std_dev1, weight1)
    distrib2 = (mean2, std_dev2, weight2)
    normals = [distrib1, distrib2]
    numpy_sample = population_sample([(mean1, std_dev1, weight1), (mean2, std_dev2, weight2)], population)
    samples = [(float(sample[0]), sample[1]) for sample in numpy_sample]
    set1 = [s[0] for s in samples if s[1] == distrib1]
    set2 = [s[0] for s in samples if s[1] == distrib2]
    avg1 = sum(set1)/len(set1)
    avg2 = sum(set2)/len(set2)
    overall_avg = (avg1 * weight1 + avg2 * weight2)/(weight1 + weight2)
    print("OVERALL AVG" + str(overall_avg))
    print(f"avg1 {avg1}")
    print(f"avg2 {avg2}")
    group_belief = [avg1 if s[1] == distrib1 else avg2 for s in samples]
    avg_belief = [overall_avg for s in samples]
    low_cost_test = healthcare.MedicalTest(0.6, 0.6, 0.5)
    high_cost_test = healthcare.MedicalTest(0.60, 0.60, 0.5)
    tests = [low_cost_test, low_cost_test, high_cost_test]
    rt = generate_personal_rt(100, 10, 30, 10, population)
    only_test_one = [low_cost_test]
    only_test_two = [high_cost_test]
    probs = [s[0] for s in samples]
    
    print("4")
    pos = run_sim2(rt, tests, probs, "pos", population, bel_default=False)
    print("5")
    neg = run_sim2(rt, tests, probs, "neg", population, bel_default=False)

    print("bel_pos_group")
    posgroup = run_sim2(rt, tests, probs, "pos", population, believed_probs=group_belief, bel_default=False)
    print("bel_neg_group")
    neggroup = run_sim2(rt, tests, probs, "neg", population, believed_probs=group_belief, bel_default=False)


    print("bel_pos_mean")
    posmean = run_sim2(rt, tests, probs, "pos", population, believed_probs=avg_belief, bel_default=False)
    print("bel_neg_mean")
    negmean = run_sim2(rt, tests, probs, "neg", population, believed_probs=avg_belief, bel_default=False)


    print(f"pos: {pos[1]}: {pos[2]}")
    print(f"neg: {neg[1]}: {neg[2]}")
    print(f"posgroup: {posgroup[1]}: {posgroup[2]}")
    print(f"neggroup: {neggroup[1]}: {neggroup[2]}")
    print(f"posmean: {posmean[1]}: {posmean[2]}")
    print(f"negmean: {negmean[1]}: {negmean[2]}")



def samp_test5():
    numpy.random.seed(4243)
    random.seed(4243)
    mean1 = 0.15
    mean2 = 0.45
    mean1 = logit(mean1)
    mean2 = logit(mean2)
    std_dev1 = 0.8
    std_dev2 = 2
    weight1 = 5
    weight2 = 1
    population = 1000000
    distrib1 = (mean1, std_dev1, weight1)
    distrib2 = (mean2, std_dev2, weight2)
    normals = [distrib1, distrib2]
    numpy_sample = population_sample([(mean1, std_dev1, weight1), (mean2, std_dev2, weight2)], population)
    samples = [(float(sample[0]), sample[1]) for sample in numpy_sample]
    set1 = [s[0] for s in samples if s[1] == distrib1]
    set2 = [s[0] for s in samples if s[1] == distrib2]
    avg1 = sum(set1)/len(set1)
    avg2 = sum(set2)/len(set2)
    overall_avg = (avg1 * weight1 + avg2 * weight2)/(weight1 + weight2)
    print(f"avg1 {avg1}")
    print(f"avg2 {avg2}")
    print("overall " + str(overall_avg))
    group_belief = [avg1 if s[1] == distrib1 else avg2 for s in samples]
    avg_belief = [overall_avg for s in samples]
    low_cost_test = healthcare.MedicalTest(0.6, 0.6, 0.5)
    high_cost_test = healthcare.MedicalTest(0.90, 0.90, 6)
    tests = [low_cost_test, high_cost_test]
    rt = generate_personal_rt(100, 10, 30, 10, population)
    only_test_one = [low_cost_test]
    only_test_two = [high_cost_test]
    probs = [s[0] for s in samples]
    


    print("4")
    singlopt1 = run_sim2(rt, only_test_one, probs, "opt", population)
    print("5")
    singlopt2 = run_sim2(rt, only_test_two, probs, "opt", population)
    #print("6")
    #single1o = run_sim2(rt, only_test_one, probs, "fast", population, believed_probs=avg_belief)
    #print("6")
    #single2o = run_sim2(rt, only_test_two, probs, "fast", population, believed_probs=avg_belief)


    print(f"singlopt1: {singlopt1[1]}: {singlopt1[2]}")
    print(f"singlopt2: {singlopt2[1]}: {singlopt2[2]}")
    #print(f"single1o: {single1o[1]}: {single1o[2]}")
    #print(f"single2o: {single2o[1]}: {single2o[2]}")


    #print(str(len(set1) + len(set2)))
    
    #print(numpy_sample[:10])
    #print("samp")
    #print(samples[:10])
    #print("10")
    #print(samples[0][1][0])
    #return
    #for s in samples:
    #    print(s[0])




    #print(f"optimal: {fmean} : {fstddev}")
    #print(f"optimal group: {fgmean} : {fgstddev}")
    #print(f"optimal overall: {fomean} : {fostddev}")
    #print(f"believe positive: {posmean} : {posstddev}")
    #print(f"believe negative: {negmean} : {negstddev}")
    #print(f"thresh: {threshmean} : {threshstddev}")
    #print(f"thresh group: {threshgmean} : {threshgstddev}")
    #print(f"thresh overall: {threshomean} : {threshostddev}")


def samp_test6():
    numpy.random.seed(4242)
    random.seed(4242)
    mean1 = 0.15
    mean2 = 0.45
    mean1 = logit(mean1)
    mean2 = logit(mean2)
    std_dev1 = 0.8
    std_dev2 = 2
    weight1 = 5
    weight2 = 1
    population = 1000000
    distrib1 = (mean1, std_dev1, weight1)
    distrib2 = (mean2, std_dev2, weight2)
    normals = [distrib1, distrib2]
    numpy_sample = population_sample([(mean1, std_dev1, weight1), (mean2, std_dev2, weight2)], population)
    samples = [(float(sample[0]), sample[1]) for sample in numpy_sample]
    set1 = [s[0] for s in samples if s[1] == distrib1]
    set2 = [s[0] for s in samples if s[1] == distrib2]
    avg1 = sum(set1)/len(set1)
    avg2 = sum(set2)/len(set2)
    overall_avg = (avg1 * weight1 + avg2 * weight2)/(weight1 + weight2)
    print(f"avg1 {avg1}")
    print(f"avg2 {avg2}")
    group_belief = [avg1 if s[1] == distrib1 else avg2 for s in samples]
    avg_belief = [overall_avg for s in samples]
    low_cost_test = healthcare.MedicalTest(0.65, 0.65, 1)
    high_cost_test = healthcare.MedicalTest(0.90, 0.90, 6)
    tests = [low_cost_test, low_cost_test, low_cost_test]
    rt = generate_personal_rt(100, 10, 30, 10, population)
    only_test_one = [low_cost_test]
    only_test_two = [high_cost_test]
    probs = [s[0] for s in samples]


    print("6")
    thresh = run_sim2(rt, tests, probs, "thresh", population)
    print("7")
    threshg = run_sim2(rt, tests, probs, "thresh", population, believed_probs=group_belief)
    print("8")
    thresho = run_sim2(rt, tests, probs, "thresh", population, believed_probs=avg_belief)


    print(f"thresh: {thresh[1]}: {thresh[2]}")
    print(f"thresh group: {threshg[1]}: {threshg[2]}")
    print(f"thresh overall: {thresho[1]}: {thresho[2]}")


    



def threshtest():
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    #test = healthcare.MedicalTest(0.60, 0.60, 1)
    test2 = healthcare.MedicalTest(0.85, 0.85, 5)
    tests = [test2]
    sim = ThreshSimulation(risk, treatment, tests)
    sim.basic_lb_ub()
    print(sim.lb)
    print(sim.ub)


def test_fast():
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    test = healthcare.MedicalTest(0.65, 0.65, 1)
    test2 = healthcare.MedicalTest(0.9, 0.9, 5)
    tests = [test, test, test2]
    solver = FastSingleTest(risk, treatment, tests)
    solver.solve2()
    #print(solver.options)
    for key in solver.options:
        print("KEY: " + str(key))
        print(solver.options[key])
    
    total = 0
    for i in range(100000):
        total += solver.simulate(0.30)
    print("AVG" + str(total/100000))

    total = 0
    sim = SmartSimulation(risk, treatment, tests)
    sim.calculate(100000)
    for i in range(100000):
        total += sim.simulate(0.30)
    print("AVG" + str(total/100000))
    #print(solver.intersections)


def logit_test():
    p1 = 0.01
    p2 = 0.99
    shift = find_shift(p1, p2)
    print(f"shift: {shift}")
    orig_p2 = apply_shift(p1, shift)
    print(f"orig_p2: {orig_p2}")

    #print(orig_p2)
    #print(apply_shift(0.5, find_shift(0.5, 0.2)))


def shift_test():
    initial_prob = 0.90
    believed_prob = 0.10
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    test = healthcare.MedicalTest(0.65, 0.65, 1)
    #test2 = healthcare.MedicalTest(0.9, 0.9, 5)
    tests = [test, test]
    solver = FastSingleTest(risk, treatment, tests)
    solver.solve2()
    print(solver.simulate(initial_prob, verbose=True, believed_prob=believed_prob))


def opt_test():
    test = healthcare.MedicalTest(0.80, 0.80, 1)
    risk = 100
    treatment = healthcare.Treatment(30, 0.10, 100, -1)
    decision_tree = (("R", test, ("R", test, "T")), test, (("R", test, "T"), test, "T"))
    sim = OptionTest(risk, treatment, decision_tree=decision_tree)
    for i in range(30):
        cost = sim.simulate(0.40, verbose=True)
        print("FINAL COST: " + str(cost) + "\n")
    

def bel_pos_order_test():
    initial_prob = 0.3
    risk = 100
    treatment = healthcare.Treatment(30, 0.1, 100, -1)
    test1 = healthcare.MedicalTest(1, 0.55, 1)
    test2 = healthcare.MedicalTest(0.01, 1, 1)
    test3 = healthcare.MedicalTest(0.6, 0.6, 1)
    tests = [test1, test3, test2]
    best_order = find_best_pos(initial_prob, risk, treatment=treatment, tests=tests)
    print("\n")
    find_best_pos(initial_prob, risk, treatment=treatment, tests=[test3])
    print("\n")
    for t in best_order:
        print(str(t))


def bel_pos_order_test():
    initial_prob = 0.3
    risk = 100
    treatment = healthcare.Treatment(30, 0.1, 100, -1)
    test1 = healthcare.MedicalTest(0.6, 0.6, 0.5)
    test2 = healthcare.MedicalTest(0.6, 0.6, 0.5)
    test3 = healthcare.MedicalTest(0.6, 0.6, 0.5)
    tests = [test1, test3, test2]
    best_order = find_best_pos2(initial_prob, risk, treatment=treatment, tests=tests)
    print("\n")
    #find_best_pos(initial_prob, risk, treatment=treatment, tests=[test3])
    print("\n")
    for t in best_order:
        print(str(t))



def main():
    print("Believe positive:")
    bel_pos_test()
    print("Believe negative:")
    bel_neg_test()
    print("Optimal strategy:")
    smart_sim_test()


if __name__ == "__main__":
    #shift_test()
    samp_test4()
    #bel_pos_order_test()



#print(str(generate_combinations(4, 2)))