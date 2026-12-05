# Error Analysis — `baseline_keywords_dev` (dev)

Total contract-category errors: **228**

## Error Type Distribution

| Error Type | Count | Share |
|---|---:|---:|
| `missed_clause` | 152 | 66.7% |
| `partial_span_mismatch` | 36 | 15.8% |
| `false_positive_on_absent` | 22 | 9.6% |
| `wrong_span_low_overlap` | 18 | 7.9% |

## Top 20 Worst Cases for Manual Review

### 1. `ADUROBIOTECH,INC_06_02_2020-EX-10.7-CONSULTING AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Aduro shall be the sole and exclusive owner of, and Consultant hereby assigns to Aduro, any and all writings, documents, work product, inventions, developments, improvements, discoveries, know-how, processes, chemical en

### 2. `AimmuneTherapeuticsInc_20200205_8-K_EX-10.3_11967170_EX-10.3_Development Agreement` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Neither Party may assign or transfer this Agreement or any rights or obligations hereunder without the prior written consent of the other Party, except that a Party may make such an assignment or transfer without the oth

### 3. `BICYCLETHERAPEUTICSPLC_03_10_2020-EX-10.11-SERVICE AGREEMENT` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=2, fn=0)
- **Gold:** (none)
- **Pred:** Severance Pay and Benefits Upon Termination by the Company without Cause or by the Executive for Good Reason outside the Change in Control Period. | 11.7 If your employment is terminated on account of your death or by the Company without Cause (being for any reason not covered by paragraph 11.3), or you terminate your employment for Good Reason (as provided in paragr

### 4. `BONTONSTORESINC_04_20_2018-EX-99.3-AGENCY AGREEMENT` — **Expiration Date** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Subject to satisfaction of the conditions precedent set forth in Section 10 hereof, the GOB Sale shall commence at each Store on a date determined by Agent in its sole discretion after the occurrence of the Closing (the 

### 5. `CORIOINC_07_20_2000-EX-10.5-LICENSE AND HOSTING AGREEMENT` — **Termination For Convenience** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** The following Sections shall survive the         termination or expiration of this Agreement for any reason: 4.2, 5.3, 7,         8, 9, 10, 12 and 14.

### 6. `CORIOINC_07_20_2000-EX-10.5-LICENSE AND HOSTING AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=2, fn=0)
- **Gold:** (none)
- **Pred:** Commerce One represents and warrants to         Corio that (a) Commerce One is the sole and exclusive owner of the         Software; | The foregoing are         Corio's sole and exclusive remedies for breach of product warranty.

### 7. `DataCallTechnologies_20060918_SB-2A_EX-10.9_944510_EX-10.9_Content License Agreement` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** 5.2  In the  alternative,  if  LICENSOR  is  not  the  sole  and  exclusive           owner  of  all  of  the  foregoing intellectual property rights to the           Content,  LICENSOR  has  been  granted  by  the  owne

### 8. `EMERALDHEALTHTHERAPEUTICSINC_06_10_2020-EX-4.5-CONSULTING AGREEMENT - DR. GAETANO MORELLO N.D. INC.` — **Change Of Control** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** (e) "Change of control" means: (i) a person other than the current control person or persons of the Company (as that term is defined in the Securities Act (British Columbia) or other applicable securities legislation) be

### 9. `ENTRUSTINC_07_24_1998-EX-10.5-STRATEGIC ALLIANCE AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=2, fn=0)
- **Gold:** (none)
- **Pred:** At NTL's option and upon NTL's request, Entrust              ---------------                                                  shall promptly enter into a non-exclusive reseller agreement with NTL, on behalf of Nortel, in | ETI acknowledges that NTL may have     --------------------------------------                                         entered into exclusive license arrangements with other corporations or legal     entities.

### 10. `ExactSciencesCorp_20180822_8-K_EX-10.1_11331629_EX-10.1_Promotion Agreement` — **Renewal Term** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=2, fn=0)
- **Gold:** (none)
- **Pred:** 1.94 "Renewal Term" shall have the meaning set forth in Section 8.2. | This Agreement shall be effective as of the Effective Date and shall continue in effect through December 31, 2021 and any Renewal Term (the "Term"), unless terminated earlier as set forth herein.

### 11. `FuelcellEnergyInc_20191106_8-K_EX-10.1_11868007_EX-10.1_Development Agreement` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** ExxonMobil will have the sole responsibility and the exclusive right to prepare, file, prosecute, and maintain Program Patents pursuant to Paragraph 6.01 (Ownership of Program Results).

### 12. `GluMobileInc_20070319_S-1A_EX-10.09_436630_EX-10.09_Content License Agreement3` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=2, fn=0)
- **Gold:** (none)
- **Pred:** Grant of Rights: Fox grants to Licensee a limited, non-exclusive right and license to distribute the following Wireless Products in connection with the Property "ICE AGE: THE MELTDOWN" in the United States: (A) 2 Scrat v | Fox also grants Licensee a limited, non-exclusive right and license to distribute the following Wireless Products in connection with the Property "ICE AGE 2" outside of the United States: (A) 4 Scrat voicetones;

### 13. `IMMUNOMEDICSINC_08_07_2019-EX-10.1-PROMOTION AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Company acknowledges and agrees that Janssen or one of its Affiliates (a) is the sole and exclusive owner of all rights in and to the Product Trademarks and any other Trademarks of Janssen, including any form or embodime

### 14. `INGEVITYCORP_05_16_2016-EX-10.5-INTELLECTUAL PROPERTY AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** For the avoidance of doubt, and without limiting the foregoing, as between the Parties, the Enforcing Party shall have the sole and exclusive right to settle, or enter into a voluntary consent judgment with respect to, a

### 15. `IdeanomicsInc_20160330_10-K_EX-10.26_9512211_EX-10.26_Content License Agreement` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Licensor hereby grants Licensee a non-exclusive license to use the logos, trademarks and service marks used by Licensor to identify the Titles (collectively, "Licensor Marks") in connection with the use of the Titles as 

### 16. `KALLOINC_11_03_2011-EX-10.1-STRATEGIC ALLIANCE AGREEMENT` — **Termination For Convenience** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=2, fn=0)
- **Gold:** (none)
- **Pred:** c) On Termination: Notwithstanding any terms of this agreement to the contrary, upon termination of this Agreement  for any reason whatsoever, Kallo, unless otherwise agreed, shall set aside the Agent's Book of Business  | d) Rights: Upon termination of this Agreement for any reason and unless otherwise agreed, all rights granted to Agent  shall immediately cease and Agent shall immediately return to Kallo all Kallo Products and confidenti

### 17. `RemarkHoldingsInc_20081114_10-Q_EX-10.24_2895649_EX-10.24_Content License Agreement` — **Termination For Convenience** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=2, fn=0)
- **Gold:** (none)
- **Pred:** The termination or expiration of this Agreement for any reason shall not affect either party's rights or obligations arising prior to the effective date of such termination. | Sections 1, 2, 3, 4, 6.1(ii), 6.3, 6.4, 6.5, 7, 8, 9, 10 and 11 shall survive the expiration or termination of this Agreement for any reason.

### 18. `SPARKLINGSPRINGWATERHOLDINGSLTD_07_03_2002-EX-10.13-SOFTWARE LICENSE AND MAINTENANCE AGREEMENT` — **Exclusivity** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** (b)    Garman hereby grants to Sparkling, a perpetual, fully paid, non-exclusive license entitling Sparkling to use and reproduce the Codes deposited with it pursuant to Section (a) to change, update, add to, or substitu

### 19. `SPARKLINGSPRINGWATERHOLDINGSLTD_07_03_2002-EX-10.13-SOFTWARE LICENSE AND MAINTENANCE AGREEMENT` — **Uncapped Liability** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** The limitation of liability in this Section 15 shall not apply to breaches of Sections 13 and 14.

### 20. `SPHERE3DCORP_06_24_2020-EX-10.12-CONSULTING AGREEMENT` — **Non-Compete** (`false_positive_on_absent`)
- Best Jaccard: `0.0000` (tp=0, fp=1, fn=0)
- **Gold:** (none)
- **Pred:** Consultant is not under any legal obligation, including any obligation of confidentiality or non-competition, which prevents Consultant from executing or fully performing this Consulting Agreement, or which would render 
