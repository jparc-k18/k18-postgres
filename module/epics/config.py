DB_CONFIG = {
  "host": "localhost",
  "port": 5432,
  "dbname": "k18db",
  "user": "sks",
  "password": 'beamtime'
}

INTERVAL = 10.0

### ACC STATUS ###
ACC_PVS = {
  "run_no":               "HDSYS:RUN_NO",
  "shot_no":              "HDSYS:SHOT_NO",
  "mr_cycle":             "HDSYS:MR_CYCLE",
  "mr_power":             "HDSYS:MR_POWER",
  "dcct_mr_power":        "MRMON:DCCT_073_1:VAL:MRPWR",
  "opr_mode":             "HDSYS:OPR:MODE",
  "mr_p3_intensity":      "HDMON:MR_P3:INTENSITY",
  "syim_power":           "HDMON:SYIM:POWER",
  "syim_intensity":       "HDMON:SYIM:INTENSITY",
  "bdmpim_intensity":     "HDMON:BDMPIM:INTENSITY",
  "duty":                 "MRSLW:SXOPR_D2:VAL:DUTY",
  "extraction_efficiency":"MRSLW:SXOPR_D2:VAL:ExtEffi",
  "spill_length":         "MRSLW:SXOPR_D2:VAL:SpLen",
  "t1in_mean_x":          "HDRGPM:T1IN:MEAN_X",
  "t1in_mean_y":          "HDRGPM:T1IN:MEAN_Y",
  "t1in_sigma_x":         "HDRGPM:T1IN:SIGMA_X",
  "t1in_sigma_y":         "HDRGPM:T1IN:SIGMA_Y",
}

### PPS STATUS ###
PPS_PVS = {
  "k18_cntr1_1s":         "HDPPS:K18:CNTR1_1S",
  "k18_cntr1_intg_hr":    "HDPPS:K18:CNTR1_INTG_HR",
  "k18br_cntr1_1s":       "HDPPS:K18BR:CNTR1_1S",
  "k18br_cntr1_intg_hr":  "HDPPS:K18BR:CNTR1_INTG_HR",
  "org0201g_level":       "RADHD:ORG0201G:VAL:LEVEL",
  "org0201n_level":       "RADHD:ORG0201N:VAL:LEVEL",
  "org0202g_level":       "RADHD:ORG0202G:VAL:LEVEL",
  "org0202n_level":       "RADHD:ORG0202N:VAL:LEVEL",
}

### SLITS ###
SLITS_PVS = {
  "ifh_left":             "SLIT:IFH:LEFT",
  "ifh_right":            "SLIT:IFH:RIGHT",
  "ifv_lower":            "SLIT:IFV:LOWER",
  "ifv_upper":            "SLIT:IFV:UPPER",
  "mass1_lower":          "SLIT:MASS1:LOWER",
  "mass1_upper":          "SLIT:MASS1:UPPER",
  "mass2_lower":          "SLIT:MASS2:LOWER",
  "mass2_upper":          "SLIT:MASS2:UPPER",
  "mom_left":             "SLIT:MOM:LEFT",
  "mom_right":            "SLIT:MOM:RIGHT",
}

### SEPARATOR ####
SEPARATOR_PVS = {
  "ess1_neg_imon":        "HDESS:K18_ESS1:NEG_IMON",
  "ess1_neg_vmon":        "HDESS:K18_ESS1:NEG_VMON",
  "ess1_neg_vset":        "HDESS:K18_ESS1:NEG_VSET",
  "ess1_pos_imon":        "HDESS:K18_ESS1:POS_IMON",
  "ess1_pos_vmon":        "HDESS:K18_ESS1:POS_VMON",
  "ess1_pos_vset":        "HDESS:K18_ESS1:POS_VSET",
  "ess1_ccg_pmon":        "HDESS:K18_ESS1:CCG_PMON",
  "ess2_neg_imon":        "HDESS:K18_ESS2:NEG_IMON",
  "ess2_neg_vmon":        "HDESS:K18_ESS2:NEG_VMON",
  "ess2_neg_vset":        "HDESS:K18_ESS2:NEG_VSET",
  "ess2_pos_imon":        "HDESS:K18_ESS2:POS_IMON",
  "ess2_pos_vmon":        "HDESS:K18_ESS2:POS_VMON",
  "ess2_pos_vset":        "HDESS:K18_ESS2:POS_VSET",
  "ess2_ccg_pmon":        "HDESS:K18_ESS2:CCG_PMON",
}

### MAGENETS ###

# ==================================================
# Magnet
# ==================================================

MAGNET_PVS = {
    "ALine": {
        "AK18D1": {
            "cmon": "HDPS:AK18D1:CMON",
            "cset": "HDPS:AK18D1:CSET",
            "pol":  "HDPS:AK18D1:POL",
        },
        "AK11D1": {
            "cmon": "HDPS:AK11D1:CMON",
            "cset": "HDPS:AK11D1:CSET",
            "pol":  "HDPS:AK11D1:POL",
        },
        "AH18": {
            "cmon": "HDPS:AH18:CMON",
            "cset": "HDPS:AH18:CSET",
            "pol":  "HDPS:AH18:POL",
        },
    },

    "BLine": {
        "BSM1": {
            "cmon": "HDPS:BSM1:CMON",
            "cset": "HDPS:BSM1:CSET",
            "pol":  "HDPS:BSM1:POL",
        },
    },

    "K18 Beam Line": {
        "K18CM1": {
            "cmon": "HDPS:K18CM1:CMON",
            "cset": "HDPS:K18CM1:CSET",
            "pol":  "HDPS:K18CM1:POL",
        },
        "K18CM2": {
            "cmon": "HDPS:K18CM2:CMON",
            "cset": "HDPS:K18CM2:CSET",
            "pol":  "HDPS:K18CM2:POL",
        },
        "K18CM3": {
            "cmon": "HDPS:K18CM3:CMON",
            "cset": "HDPS:K18CM3:CSET",
            "pol":  "HDPS:K18CM3:POL",
        },
        "K18CM4": {
            "cmon": "HDPS:K18CM4:CMON",
            "cset": "HDPS:K18CM4:CSET",
            "pol":  "HDPS:K18CM4:POL",
        },
        "K18D2": {
            "cmon": "HDPS:K18D2:CMON",
            "cset": "HDPS:K18D2:CSET",
            "pol":  "HDPS:K18D2:POL",
        },
        "K18D3": {
            "cmon": "HDPS:K18D3:CMON",
            "cset": "HDPS:K18D3:CSET",
            "pol":  "HDPS:K18D3:POL",
        },
        "K18D4": {
            "cmon": "HDPS:K18D4:CMON",
            "cset": "HDPS:K18D4:CSET",
            "pol":  "HDPS:K18D4:POL",
        },
        "K18D4s": {
            "cmon": "HDPS:K18D4S:CMON",
            "cset": "HDPS:K18D4S:CSET",
            "pol":  "HDPS:K18D4S:POL",
        },
        "K18O1": {
            "cmon": "HDPS:K18O1:CMON",
            "cset": "HDPS:K18O1:CSET",
            "pol":  "HDPS:K18O1:POL",
        },
        "K18O2": {
            "cmon": "HDPS:K18O2:CMON",
            "cset": "HDPS:K18O2:CSET",
            "pol":  "HDPS:K18O2:POL",
        },
        "K18O3": {
            "cmon": "HDPS:K18O3:CMON",
            "cset": "HDPS:K18O3:CSET",
            "pol":  "HDPS:K18O3:POL",
        },
        "K18Q1": {
            "cmon": "HDPS:K18Q1:CMON",
            "cset": "HDPS:K18Q1:CSET",
            "pol":  "HDPS:K18Q1:POL",
        },
        "K18Q2": {
            "cmon": "HDPS:K18Q2:CMON",
            "cset": "HDPS:K18Q2:CSET",
            "pol":  "HDPS:K18Q2:POL",
        },
        "K18Q3": {
            "cmon": "HDPS:K18Q3:CMON",
            "cset": "HDPS:K18Q3:CSET",
            "pol":  "HDPS:K18Q3:POL",
        },
        "K18Q4": {
            "cmon": "HDPS:K18Q4:CMON",
            "cset": "HDPS:K18Q4:CSET",
            "pol":  "HDPS:K18Q4:POL",
        },
        "K18Q5": {
            "cmon": "HDPS:K18Q5:CMON",
            "cset": "HDPS:K18Q5:CSET",
            "pol":  "HDPS:K18Q5:POL",
        },
        "K18Q6": {
            "cmon": "HDPS:K18Q6:CMON",
            "cset": "HDPS:K18Q6:CSET",
            "pol":  "HDPS:K18Q6:POL",
        },
        "K18Q7": {
            "cmon": "HDPS:K18Q7:CMON",
            "cset": "HDPS:K18Q7:CSET",
            "pol":  "HDPS:K18Q7:POL",
        },
        "K18Q8": {
            "cmon": "HDPS:K18Q8:CMON",
            "cset": "HDPS:K18Q8:CSET",
            "pol":  "HDPS:K18Q8:POL",
        },
        "K18Q9": {
            "cmon": "HDPS:K18Q9:CMON",
            "cset": "HDPS:K18Q9:CSET",
            "pol":  "HDPS:K18Q9:POL",
        },
        "K18Q10": {
            "cmon": "HDPS:K18Q10:CMON",
            "cset": "HDPS:K18Q10:CSET",
            "pol":  "HDPS:K18Q10:POL",
        },
        "K18Q11": {
            "cmon": "HDPS:K18Q11:CMON",
            "cset": "HDPS:K18Q11:CSET",
            "pol":  "HDPS:K18Q11:POL",
        },
        "K18Q12": {
            "cmon": "HDPS:K18Q12:CMON",
            "cset": "HDPS:K18Q12:CSET",
            "pol":  "HDPS:K18Q12:POL",
        },
        "K18Q13": {
            "cmon": "HDPS:K18Q13:CMON",
            "cset": "HDPS:K18Q13:CSET",
            "pol":  "HDPS:K18Q13:POL",
        },
        "K18S1": {
            "cmon": "HDPS:K18S1:CMON",
            "cset": "HDPS:K18S1:CSET",
            "pol":  "HDPS:K18S1:POL",
        },
        "K18S2": {
            "cmon": "HDPS:K18S2:CMON",
            "cset": "HDPS:K18S2:CSET",
            "pol":  "HDPS:K18S2:POL",
        },
        "K18S3": {
            "cmon": "HDPS:K18S3:CMON",
            "cset": "HDPS:K18S3:CSET",
            "pol":  "HDPS:K18S3:POL",
        },
        "K18S4": {
            "cmon": "HDPS:K18S4:CMON",
            "cset": "HDPS:K18S4:CSET",
            "pol":  "HDPS:K18S4:POL",
        },
    },

    "S2S": {
        "S2SQ1": {
            "cmon": "HDPS:S2SQ1:CMON",
            "cset": "HDPS:S2SQ1:CSET",
            "pol":  "HDPS:S2SQ1:POL",
        },
        "S2SQ2": {
            "cmon": "HDPS:S2SQ2:CMON",
            "cset": "HDPS:S2SQ2:CSET",
            "pol":  "HDPS:S2SQ2:POL",
        },
        "S2SD1": {
            "cmon": "HDPS:S2SD1:CMON",
            "cset": "HDPS:S2SD1:CSET",
            "pol":  "HDPS:S2SD1:POL",
        },
    },
}
