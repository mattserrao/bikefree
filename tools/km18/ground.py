"""The ground beside the road: no apron or side street laid in folds over a bank, no gate or wall of a yard hung on the bank below its house."""


def apply(S):
    S['andenes'].update(apronFlat=.16, maxGrade=.2)
    S['homes']['yardFlat'] = 1.2
