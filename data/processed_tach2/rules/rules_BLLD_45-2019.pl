:- use_module(library(scasp)).
% Sinh bởi src/rules.py (bước 1.8); mỗi quy tắc ghi đơn vị nguồn.

% r0001 BLLD_45-2019.D2.K3 (compiled)
work(X) :- foreign_worker(X), in_vietnam(X).
% r0002 BLLD_45-2019.D2.K4 (compiled)
directly_related_to_labor_relations(X) :- other_agency_organization_individual(X).
% r0003 BLLD_45-2019.D3.K1 (compiled)
employee(X) :- person(X), work(X), under_agreement(X), receive_wage(X), under_management_direction_supervision(X), not blocked(r0003, X).
% r0004 BLLD_45-2019.D3.K1 (compiled)
minimum_working_age_is_15(X) :- employee(X), not case_specified_in_section_1_chapter_xi(X), not blocked(r0004, X).
% r0005 BLLD_45-2019.D3.K2 (compiled)
employer(X) :- enterprise_agency_org_coop_household_individual(X), hire_and_employ_to_work_for_oneself(X), under_agreement(X).
% r0006 BLLD_45-2019.D3.K2 (compiled)
must_have_full_civil_act_capacity(X) :- employer(X), individual(X).
% r0007 BLLD_45-2019.D3.K3 (compiled)
grassroots_employee_representative_organization(X) :- organization(X), voluntarily_established_by_employees(X), aim_to_protect_employees_lawful_rights(X).
% r0008 BLLD_45-2019.D3.K3 (compiled)
include_grassroots_trade_union(X) :- grassroots_employee_representative_organization(X).
% r0009 BLLD_45-2019.D3.K3 (compiled)
include_employees_organization_at_enterprise(X) :- grassroots_employee_representative_organization(X).
% r0010 BLLD_45-2019.D3.K4 (compiled)
employers_representative_organization(X) :- lawfully_established_organization(X), represent_employers_lawful_rights_and_interests(X), in_labor_relations(X), protect_employers_lawful_rights_and_interests(X).
% r0011 BLLD_45-2019.D3.K5 (compiled)
labor_relations(X) :- social_relations_arising_in_employment(X).
% r0012 BLLD_45-2019.D3.K5 (compiled)
include_individual_labor_relations(X) :- labor_relations(X).
% r0013 BLLD_45-2019.D3.K5 (compiled)
include_collective_labor_relations(X) :- labor_relations(X).
% r0014 BLLD_45-2019.D3.K6 (compiled)
worker_without_labor_relations(X) :- person(X), work(X), -hired_under_employment_contract(X).
% r0015 BLLD_45-2019.D3.K7 (compiled)
forced_labor(X) :- force_employee_to_work_against_will(X), use_force(X).
% r0016 BLLD_45-2019.D3.K7 (compiled)
forced_labor(X) :- force_employee_to_work_against_will(X), threaten_to_use_force(X).
% r0017 BLLD_45-2019.D3.K7 (compiled)
forced_labor(X) :- force_employee_to_work_against_will(X), other_tricks(X).
% r0018 BLLD_45-2019.D3.K8 (compiled)
discrimination_in_employment(X) :- based_on_discrimination_grounds(X), affect_equal_employment_or_career_opportunity(X), act_of_differentiation(X).
% r0019 BLLD_45-2019.D3.K8 (compiled)
discrimination_in_employment(X) :- based_on_discrimination_grounds(X), affect_equal_employment_or_career_opportunity(X), act_of_exclusion(X).
% r0020 BLLD_45-2019.D3.K8 (compiled)
discrimination_in_employment(X) :- based_on_discrimination_grounds(X), affect_equal_employment_or_career_opportunity(X), act_of_preference(X).
% r0021 BLLD_45-2019.D3.K8 (compiled)
-discrimination_in_employment(X) :- distinction_based_on_inherent_job_requirements(X).
% r0022 BLLD_45-2019.D3.K8 (compiled)
-discrimination_in_employment(X) :- maintain_protect_jobs_for_vulnerable_workers(X).
% r0023 BLLD_45-2019.D3.K9 (compiled)
sexual_harassment_at_workplace(X) :- sexual_conduct_towards_another_person(X), at_workplace(X), -wanted_or_accepted(X).
% r0024 BLLD_45-2019.D3.K9 (compiled)
workplace(X) :- actually_work_at_any_location(X), under_agreement_or_assignment_of_employer(X).
% r0025 BLLD_45-2019.D5.K1.a (compiled)
may_work(X) :- employee(X).
% r0026 BLLD_45-2019.D5.K1.a (compiled)
may_freely_choose_employment(X) :- employee(X).
% r0027 BLLD_45-2019.D5.K1.a (compiled)
may_freely_choose_workplace(X) :- employee(X).
% r0028 BLLD_45-2019.D5.K1.a (compiled)
may_freely_choose_occupation(X) :- employee(X).
% r0029 BLLD_45-2019.D5.K1.a (compiled)
may_freely_choose_vocational_training(X) :- employee(X).
% r0030 BLLD_45-2019.D5.K1.a (compiled)
may_freely_choose_to_improve_occupational_skills(X) :- employee(X).
% r0031 BLLD_45-2019.D5.K1.a (compiled)
may_neg_discrimination_in_employment(X) :- employee(X).
% r0032 BLLD_45-2019.D5.K1.a (compiled)
may_neg_forced_labor(X) :- employee(X).
% r0033 BLLD_45-2019.D5.K1.a (compiled)
may_neg_sexual_harassment_at_workplace(X) :- employee(X).
% r0034 BLLD_45-2019.D5.K1.b (compiled)
may_receive_agreed_wage_based_on_occupational_skills(X) :- employee(X).
% r0035 BLLD_45-2019.D5.K1.b (compiled)
may_labor_protection(X) :- employee(X).
% r0036 BLLD_45-2019.D5.K1.b (compiled)
may_work_in_conditions_ensuring_safety_and_health(X) :- employee(X).
% r0037 BLLD_45-2019.D5.K1.b (compiled)
may_take_leave(X) :- employee(X), under_regime(X).
% r0038 BLLD_45-2019.D5.K1.b (compiled)
may_take_paid_annual_leave(X) :- employee(X).
% r0039 BLLD_45-2019.D5.K1.b (compiled)
may_receive_collective_welfare(X) :- employee(X).
% r0040 BLLD_45-2019.D5.K1.c (compiled)
may_establish_employee_representative_organization(X) :- employee(X).
% r0041 BLLD_45-2019.D5.K1.c (compiled)
may_establish_occupational_organization(X) :- employee(X).
% r0042 BLLD_45-2019.D5.K1.c (compiled)
may_establish_other_organization_under_law(X) :- employee(X).
% r0043 BLLD_45-2019.D5.K1.c (compiled)
may_join_employee_representative_organization(X) :- employee(X).
% r0044 BLLD_45-2019.D5.K1.c (compiled)
may_join_occupational_organization(X) :- employee(X).
% r0045 BLLD_45-2019.D5.K1.c (compiled)
may_join_other_organization_under_law(X) :- employee(X).
% r0046 BLLD_45-2019.D5.K1.c (compiled)
may_operate_in_employee_representative_organization(X) :- employee(X).
% r0047 BLLD_45-2019.D5.K1.c (compiled)
may_operate_in_occupational_organization(X) :- employee(X).
% r0048 BLLD_45-2019.D5.K1.c (compiled)
may_operate_in_other_organization_under_law(X) :- employee(X).
% r0049 BLLD_45-2019.D5.K1.c (compiled)
may_request_dialogue(X) :- employee(X).
% r0050 BLLD_45-2019.D5.K1.c (compiled)
may_participate_in_dialogue(X) :- employee(X).
% r0051 BLLD_45-2019.D5.K1.c (compiled)
may_implement_democracy_regulations(X) :- employee(X).
% r0052 BLLD_45-2019.D5.K1.c (compiled)
may_collective_bargaining(X) :- employee(X).
% r0053 BLLD_45-2019.D5.K1.c (compiled)
may_protect_own_lawful_rights_and_interests(X) :- employee(X).
% r0054 BLLD_45-2019.D5.K1.c (compiled)
may_consulted(X) :- employee(X), at_workplace(X).
% r0055 BLLD_45-2019.D5.K1.c (compiled)
may_protect_own_lawful_rights_and_interests(X) :- employee(X), at_workplace(X).
% r0056 BLLD_45-2019.D5.K1.c (compiled)
may_participate_in_management(X) :- employee(X), under_internal_regulations_of_employer(X).
% r0057 BLLD_45-2019.D5.K1.d (compiled)
may_refuse_to_work(X) :- employee(X), clear_direct_threat_to_life_or_health(X), during_work_performance(X).
% r0058 BLLD_45-2019.D5.K1.dd (compiled)
may_unilaterally_terminate_employment_contract(X) :- employee(X).
% r0059 BLLD_45-2019.D5.K1.e (compiled)
may_strike(X) :- employee(X), not blocked(r0059, X).
% r0060 BLLD_45-2019.D5.K1.g (compiled)
may_other_rights_under_law(X) :- employee(X).
% r0061 BLLD_45-2019.D5.K2.a (compiled)
must_implement_employment_contract(X) :- employee(X).
% r0062 BLLD_45-2019.D5.K2.a (compiled)
must_implement_collective_labor_agreement(X) :- employee(X).
% r0063 BLLD_45-2019.D5.K2.a (compiled)
must_implement_other_lawful_agreements(X) :- employee(X).
% r0064 BLLD_45-2019.D5.K2.b (compiled)
must_comply_with_labor_discipline(X) :- employee(X).
% r0065 BLLD_45-2019.D5.K2.b (compiled)
must_comply_with_internal_labor_regulations(X) :- employee(X).
% r0066 BLLD_45-2019.D5.K2.b (compiled)
must_under_management_direction_supervision(X) :- employee(X).
% r0067 BLLD_45-2019.D5.K2.c (compiled)
must_implement_labor_law(X) :- employee(X).
% r0068 BLLD_45-2019.D5.K2.c (compiled)
must_implement_employment_law(X) :- employee(X).
% r0069 BLLD_45-2019.D5.K2.c (compiled)
must_implement_vocational_education_law(X) :- employee(X).
% r0070 BLLD_45-2019.D5.K2.c (compiled)
must_implement_social_insurance_law(X) :- employee(X).
% r0071 BLLD_45-2019.D5.K2.c (compiled)
must_implement_health_insurance_law(X) :- employee(X).
% r0072 BLLD_45-2019.D5.K2.c (compiled)
must_implement_unemployment_insurance_law(X) :- employee(X).
% r0073 BLLD_45-2019.D5.K2.c (compiled)
must_implement_law_on_occupational_safety_and_health(X) :- employee(X).
% r0074 BLLD_45-2019.D6.K1.a (compiled)
may_recruit(X) :- employer(X), not blocked(r0074, X).
% r0075 BLLD_45-2019.D6.K1.a (compiled)
may_arrange(X) :- employer(X), not blocked(r0075, X).
% r0076 BLLD_45-2019.D6.K1.a (compiled)
may_manage(X) :- employer(X), not blocked(r0076, X).
% r0077 BLLD_45-2019.D6.K1.a (compiled)
may_direct(X) :- employer(X), not blocked(r0077, X).
% r0078 BLLD_45-2019.D6.K1.a (compiled)
may_supervise(X) :- employer(X), not blocked(r0078, X).
% r0079 BLLD_45-2019.D6.K1.a (compiled)
may_reward(X) :- employer(X), not blocked(r0079, X).
% r0080 BLLD_45-2019.D6.K1.a (compiled)
may_handle_labor_discipline_violation(X) :- employer(X), not blocked(r0080, X).
% r0081 BLLD_45-2019.D6.K1.b (compiled)
may_establish_employers_representative_organization(X) :- employer(X).
% r0082 BLLD_45-2019.D6.K1.b (compiled)
may_establish_occupational_organization(X) :- employer(X).
% r0083 BLLD_45-2019.D6.K1.b (compiled)
may_establish_other_organization_under_law(X) :- employer(X).
% r0084 BLLD_45-2019.D6.K1.b (compiled)
may_join_employers_representative_organization(X) :- employer(X).
% r0085 BLLD_45-2019.D6.K1.b (compiled)
may_join_occupational_organization(X) :- employer(X).
% r0086 BLLD_45-2019.D6.K1.b (compiled)
may_join_other_organization_under_law(X) :- employer(X).
% r0087 BLLD_45-2019.D6.K1.b (compiled)
may_operate_in_employers_representative_organization(X) :- employer(X).
% r0088 BLLD_45-2019.D6.K1.b (compiled)
may_operate_in_occupational_organization(X) :- employer(X).
% r0089 BLLD_45-2019.D6.K1.b (compiled)
may_operate_in_other_organization_under_law(X) :- employer(X).
% r0090 BLLD_45-2019.D6.K1.c (compiled)
may_request_bargaining_to_sign_collective_agreement(X) :- employer(X).
% r0091 BLLD_45-2019.D6.K1.c (compiled)
may_participate_in_labor_dispute_settlement(X) :- employer(X).
% r0092 BLLD_45-2019.D6.K1.c (compiled)
may_participate_in_strike_settlement(X) :- employer(X).
% r0093 BLLD_45-2019.D6.K1.c (compiled)
may_dialogue_with_employee_representative_organization(X) :- employer(X).
% r0094 BLLD_45-2019.D6.K1.c (compiled)
may_exchange_with_employee_representative_organization(X) :- employer(X).
% r0095 BLLD_45-2019.D6.K1.d (compiled)
may_temporarily_close_workplace(X) :- employer(X), not blocked(r0095, X).
% r0096 BLLD_45-2019.D6.K1.dd (compiled)
may_other_rights_under_law(X) :- employer(X).
% r0097 BLLD_45-2019.D6.K2.a (compiled)
must_implement_employment_contract(X) :- employer(X).
% r0098 BLLD_45-2019.D6.K2.a (compiled)
must_implement_collective_labor_agreement(X) :- employer(X).
% r0099 BLLD_45-2019.D6.K2.a (compiled)
must_implement_other_lawful_agreements(X) :- employer(X).
% r0100 BLLD_45-2019.D6.K2.a (compiled)
must_respect_honor_and_dignity(X) :- employer(X).
% r0101 BLLD_45-2019.D6.K2.b (compiled)
must_establish_mechanism(X) :- employer(X).
% r0102 BLLD_45-2019.D6.K2.b (compiled)
must_dialogue_and_exchange_with_employees_and_reps(X) :- employer(X).
% r0103 BLLD_45-2019.D6.K2.b (compiled)
must_implement_grassroots_democracy_regulations(X) :- employer(X), at_workplace(X).
% r0104 BLLD_45-2019.D6.K2.c (compiled)
must_train_retrain_and_upgrade_occupational_skills(X) :- employer(X).
% r0105 BLLD_45-2019.D6.K2.c (compiled)
must_maintain_or_transition_career_and_employment(X) :- employer(X).
% r0106 BLLD_45-2019.D6.K2.d (compiled)
must_implement_labor_law(X) :- employer(X).
% r0107 BLLD_45-2019.D6.K2.d (compiled)
must_implement_employment_law(X) :- employer(X).
% r0108 BLLD_45-2019.D6.K2.d (compiled)
must_implement_vocational_education_law(X) :- employer(X).
% r0109 BLLD_45-2019.D6.K2.d (compiled)
must_implement_social_insurance_law(X) :- employer(X).
% r0110 BLLD_45-2019.D6.K2.d (compiled)
must_implement_health_insurance_law(X) :- employer(X).
% r0111 BLLD_45-2019.D6.K2.d (compiled)
must_implement_unemployment_insurance_law(X) :- employer(X).
% r0112 BLLD_45-2019.D6.K2.d (compiled)
must_implement_law_on_occupational_safety_and_health(X) :- employer(X).
% r0113 BLLD_45-2019.D6.K2.d (compiled)
must_develop_measures_to_prevent_sexual_harassment(X) :- employer(X).
% r0114 BLLD_45-2019.D6.K2.d (compiled)
must_implement_measures_to_prevent_sexual_harassment(X) :- employer(X).
% r0115 BLLD_45-2019.D6.K2.dd (compiled)
must_participate_in_developing_national_skill_standards(X) :- employer(X).
% r0116 BLLD_45-2019.D6.K2.dd (compiled)
must_assess_occupational_skills(X) :- employer(X).
% r0117 BLLD_45-2019.D6.K2.dd (compiled)
must_recognize_occupational_skills(X) :- employer(X).
% r0118 BLLD_45-2019.D7.K1 (compiled)
established_via_dialogue_bargaining_agreement(X) :- labor_relations(X), under_principles_of_voluntariness_and_goodwill(X).
% r0119 BLLD_45-2019.D7.K3 (compiled)
join_authorities_to_support_labor_relations(X) :- trade_union(X).
% r0120 BLLD_45-2019.D7.K3 (compiled)
supervise_implementation_of_labor_law(X) :- trade_union(X).
% r0121 BLLD_45-2019.D7.K3 (compiled)
protect_employees_lawful_rights_and_interests(X) :- trade_union(X).
% r0122 BLLD_45-2019.D7.K4 (compiled)
represent_and_protect_employers_lawful_rights(X) :- employers_representative_organization(X).
% r0123 BLLD_45-2019.D7.K4 (compiled)
participate_in_building_labor_relations(X) :- employers_representative_organization(X).
% r0127 BLLD_45-2019.D8.K3 (compiled)
forbidden_sexual_harassment(X) :- at_workplace(X).
% r0135 BLLD_45-2019.D8.K5 (compiled)
forbidden_employ_untrained_workers(X) :- job_requiring_trained_workers(X).
% r0136 BLLD_45-2019.D8.K5 (compiled)
forbidden_employ_workers_without_national_skill_certificate(X) :- job_requiring_national_skill_certificate(X).
% r0150 BLLD_45-2019.D9.K1 (compiled)
employment(X) :- income_generating_labor_activity(X), -prohibit(X).
% r0151 BLLD_45-2019.D10.K1 (compiled)
may_freely_choose_employment(X) :- employee(X).
% r0152 BLLD_45-2019.D10.K1 (compiled)
may_work_for_any_employer(X) :- employee(X), at_any_location_permitted_by_law(X).
% r0153 BLLD_45-2019.D10.K2 (compiled)
may_directly_contact(X) :- employee(X).
% r0154 BLLD_45-2019.D10.K2 (compiled)
may_through_employment_service_organization(X) :- employee(X).
% r0155 BLLD_45-2019.D10.K2 (compiled)
may_seek_employment_by_aspiration_and_ability(X) :- employee(X).
% r0156 BLLD_45-2019.D11.K1 (compiled)
may_directly(X) :- employer(X), according_to_need(X).
% r0157 BLLD_45-2019.D11.K1 (compiled)
may_through_employment_service_organization(X) :- employer(X), according_to_need(X).
% r0158 BLLD_45-2019.D11.K1 (compiled)
may_through_labor_subleasing_enterprise(X) :- employer(X), according_to_need(X).
% r0159 BLLD_45-2019.D11.K1 (compiled)
may_recruit(X) :- employer(X), according_to_need(X).
% r0160 BLLD_45-2019.D11.K2 (compiled)
may_neg_pay_recruitment_costs(X) :- employee(X).
% r0161 BLLD_45-2019.D12.K1 (compiled)
must_make_labor_management_book(X) :- employer(X).
% r0162 BLLD_45-2019.D12.K1 (compiled)
must_update_labor_management_book(X) :- employer(X).
% r0163 BLLD_45-2019.D12.K1 (compiled)
must_manage_labor_management_book(X) :- employer(X).
% r0164 BLLD_45-2019.D12.K1 (compiled)
must_use_labor_management_book(X) :- employer(X).
% r0165 BLLD_45-2019.D12.K1 (compiled)
must_present_labor_management_book(X) :- employer(X), request(X).
% r0166 BLLD_45-2019.D12.K2 (compiled)
must_declare_labor_use_within_30_days_of_operation(X) :- employer(X).
% r0167 BLLD_45-2019.D12.K2 (compiled)
must_periodically_report_labor_changes_to_labor_agency(X) :- employer(X), during_operation(X).
% r0168 BLLD_45-2019.D12.K2 (compiled)
must_inform_social_insurance_agency(X) :- employer(X).
% r0169 BLLD_45-2019.D13.K1 (compiled)
employment_contract(X) :- agreement_on_paid_work_wages_and_conditions(X).
% r0170 BLLD_45-2019.D13.K1 (compiled)
employment_contract(X) :- agree_under_another_name(X), contain_paid_work_wages_and_supervision(X).
% r0171 BLLD_45-2019.D13.K2 (compiled)
must_conclude_employment_contract(X) :- employer(X), accept_to_work(X).
% r0172 BLLD_45-2019.D14.K1 (compiled)
must_concluded_in_writing(X) :- employment_contract(X), not blocked(r0172, X).
% r0173 BLLD_45-2019.D14.K1 (compiled)
must_made_in_two_copies(X) :- employment_contract(X), not blocked(r0173, X).
% r0174 BLLD_45-2019.D14.K1 (compiled)
retain_one_copy(X) :- employee(X), not blocked(r0174, X).
% r0175 BLLD_45-2019.D14.K1 (compiled)
retain_one_copy(X) :- employer(X), not blocked(r0175, X).
% r0176 BLLD_45-2019.D14.K1 (compiled)
valid_as_written_employment_contract(X) :- employment_contract(X), concluded_via_electronic_data_message(X), not blocked(r0176, X).
% r0177 BLLD_45-2019.D14.K2 (compiled)
may_enter_into_verbal_employment_contract(X) :- both_parties(X), contract_term_under_one_month(X), not blocked(r0177, X).
% r0183 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_job(X) :- employer(X).
% r0184 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_workplace(X) :- employer(X).
% r0185 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_working_conditions(X) :- employer(X).
% r0186 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_working_hours(X) :- employer(X).
% r0187 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_rest_periods(X) :- employer(X).
% r0188 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_safety_and_health(X) :- employer(X).
% r0189 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_wages(X) :- employer(X).
% r0190 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_wage_payment_form(X) :- employer(X).
% r0191 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_social_insurance(X) :- employer(X).
% r0192 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_health_insurance(X) :- employer(X).
% r0193 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_unemployment_insurance(X) :- employer(X).
% r0194 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_business_tech_secrets(X) :- employer(X).
% r0195 BLLD_45-2019.D16.K1 (compiled)
must_provide_truthful_info_on_other_contract_matters(X) :- employer(X).
% r0196 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_full_name(X) :- employee(X).
% r0197 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_date_of_birth(X) :- employee(X).
% r0198 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_gender(X) :- employee(X).
% r0199 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_place_of_residence(X) :- employee(X).
% r0200 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_education_level(X) :- employee(X).
% r0201 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_occupational_skills(X) :- employee(X).
% r0202 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_health_status(X) :- employee(X).
% r0203 BLLD_45-2019.D16.K2 (compiled)
must_provide_truthful_info_on_other_requested_matters(X) :- employee(X).
% r0204 BLLD_45-2019.D17.K1 (compiled)
forbidden_retain_original_identity_documents(X) :- employer(X).
% r0205 BLLD_45-2019.D17.K1 (compiled)
forbidden_retain_original_diplomas(X) :- employer(X).
% r0206 BLLD_45-2019.D17.K1 (compiled)
forbidden_retain_original_certificates(X) :- employer(X).
% r0207 BLLD_45-2019.D17.K2 (compiled)
forbidden_require_security_measure_for_contract(X) :- employer(X).
% r0208 BLLD_45-2019.D17.K3 (compiled)
forbidden_force_employment_contract_performance(X) :- employer(X).
% r0209 BLLD_45-2019.D17.K3 (compiled)
repay_debt(X) :- employee(X).
% r0210 BLLD_45-2019.D18.K1 (compiled)
directly_enter_into_employment_contract(X) :- employee(X), not blocked(r0210, X).
% r0211 BLLD_45-2019.D18.K2 (compiled)
may_authorize_employee_in_group(X) :- group_of_employees_aged_18_or_older(X), seasonal_or_specific_work_under_12_months(X).
% r0212 BLLD_45-2019.D18.K2 (compiled)
may_conclude_employment_contract(X) :- employee_in_group(X), seasonal_or_specific_work_under_12_months(X).
% r0213 BLLD_45-2019.D18.K2 (compiled)
must_concluded_in_writing(X) :- employment_contract(X).
% r0214 BLLD_45-2019.D18.K2 (compiled)
effective_as_concluded_with_each_employee(X) :- employment_contract(X).
% r0215 BLLD_45-2019.D18.K2 (compiled)
must_accompanied_by_list_specifying_full_name(X) :- employment_contract_signed_by_authorized_person(X).
% r0216 BLLD_45-2019.D18.K2 (compiled)
must_accompanied_by_list_specifying_date_of_birth(X) :- employment_contract_signed_by_authorized_person(X).
% r0217 BLLD_45-2019.D18.K2 (compiled)
must_accompanied_by_list_specifying_gender(X) :- employment_contract_signed_by_authorized_person(X).
% r0218 BLLD_45-2019.D18.K2 (compiled)
must_accompanied_by_list_specifying_residence(X) :- employment_contract_signed_by_authorized_person(X).
% r0219 BLLD_45-2019.D18.K2 (compiled)
must_accompanied_by_list_specifying_each_signature(X) :- employment_contract_signed_by_authorized_person(X).
% r0220 BLLD_45-2019.D18.K3.a (compiled_child_or)
person_entering_contract_on_employer_side(X) :- legal_representative_of_enterprise(X).
% r0221 BLLD_45-2019.D18.K3.a (compiled_child_or)
person_entering_contract_on_employer_side(X) :- person_authorized_under_law(X).
% r0222 BLLD_45-2019.D18.K3.b (compiled_child_or)
person_entering_contract_on_employer_side(X) :- head_of_legal_entity_agency_or_organization(X).
% r0223 BLLD_45-2019.D18.K3.b (compiled_child_or)
person_entering_contract_on_employer_side(X) :- person_authorized_under_law(X).
% r0224 BLLD_45-2019.D18.K3.c (compiled_child_or)
person_entering_contract_on_employer_side(X) :- rep_of_household_coop_group_non_legal_entity(X).
% r0225 BLLD_45-2019.D18.K3.c (compiled_child_or)
person_entering_contract_on_employer_side(X) :- person_authorized_under_law(X).
% r0226 BLLD_45-2019.D18.K3.d (compiled_child_or)
person_entering_contract_on_employer_side(X) :- directly_employ_workers(X).
% r0227 BLLD_45-2019.D18.K4.a (compiled_child_or)
person_entering_contract_on_employee_side(X) :- aged_18_or_older(X).
% r0228 BLLD_45-2019.D18.K4.b (compiled_child_or)
person_entering_contract_on_employee_side(X) :- aged_between_15_and_under_18(X), have_written_consent_of_legal_representative(X).
% r0229 BLLD_45-2019.D18.K4.c (compiled_child_or)
person_entering_contract_on_employee_side(X) :- under_15_and_legal_representative(X).
% r0230 BLLD_45-2019.D18.K4.d (compiled_child_or)
person_entering_contract_on_employee_side(X) :- lawfully_authorized_by_employees_in_group(X), conclude_employment_contract(X).
% r0231 BLLD_45-2019.D19.K1 (compiled)
may_conclude_multiple_employment_contracts(X) :- employee(X).
% r0232 BLLD_45-2019.D19.K1 (compiled)
must_ensure_full_performance_of_agreed_contents(X) :- employee(X).
% r0233 BLLD_45-2019.D19.K2 (compiled)
implemented(X) :- join_social_health_unemployment_insurance(X), conclude_multiple_employment_contracts(X), under_law_on_insurance_and_safety_and_health(X).
% r0234 BLLD_45-2019.D20.K1.a (compiled)
indefinite_term_employment_contract(X) :- employment_contract(X), -specify_term(X).
% r0235 BLLD_45-2019.D20.K1.a (compiled)
indefinite_term_employment_contract(X) :- employment_contract(X), -determine_contract_termination_time(X).
% r0236 BLLD_45-2019.D20.K1.b (compiled)
definite_term_employment_contract(X) :- employment_contract(X), specify_term_up_to_36_months_from_effective_date(X).
% r0237 BLLD_45-2019.D20.K2.a (compiled)
must_enter_into_new_employment_contract(X) :- both_parties(X), within_30_days_from_contract_expiry(X), expire(X), continue_to_work(X), applies_d20_k1_b(X).
% r0238 BLLD_45-2019.D20.K2.a (compiled)
implement_rights_obligations_and_interests(X) :- both_parties(X), -during_period_of_entering_new_contract(X), under_concluded_contract(X), expire(X), continue_to_work(X), applies_d20_k1_b(X).
% r0239 BLLD_45-2019.D20.K2.b (compiled)
become_indefinite_term_employment_contract(X) :- concluded_employment_contract(X), expiration_of_30_days_from_contract_expiry(X), -enter_into_new_employment_contract(X), applies_d20_k1_b(X), expire(X), continue_to_work(X), applies_d20_k1_b(X).
% r0240 BLLD_45-2019.D20.K2.c (compiled)
may_sign_only_once_more(X) :- both_parties(X), enter_into_new_definite_term_employment_contract(X), expire(X), continue_to_work(X), applies_d20_k1_b(X), not contract_for_hired_director_in_state_enterprise(X), not blocked(r0240, X).
% r0241 BLLD_45-2019.D20.K2.c (compiled)
must_enter_into_indefinite_term_employment_contract(X) :- both_parties(X), enter_into_new_definite_term_employment_contract(X), continue_to_work(X), expire(X), continue_to_work(X), applies_d20_k1_b(X), not contract_for_hired_director_in_state_enterprise(X), not blocked(r0241, X).
% r0242 BLLD_45-2019.D21.K1.a (compiled)
must_employer_name_address_and_signatory_title(X) :- employment_contract(X).
% r0243 BLLD_45-2019.D21.K1.b (compiled)
must_employee_signatory_personal_information(X) :- employment_contract(X).
% r0244 BLLD_45-2019.D21.K1.c (compiled)
must_job_and_workplace(X) :- employment_contract(X).
% r0245 BLLD_45-2019.D21.K1.d (compiled)
must_term_of_employment_contract(X) :- employment_contract(X).
% r0246 BLLD_45-2019.D21.K1.dd (compiled)
must_wage_payment_terms_allowances_and_additions(X) :- employment_contract(X).
% r0247 BLLD_45-2019.D21.K1.g (compiled)
must_working_hours_and_rest_periods(X) :- employment_contract(X).
% r0248 BLLD_45-2019.D21.K1.h (compiled)
must_personal_protective_equipment(X) :- employment_contract(X).
% r0249 BLLD_45-2019.D21.K1.i (compiled)
must_social_health_and_unemployment_insurance(X) :- employment_contract(X).
% r0250 BLLD_45-2019.D21.K1.k (compiled)
must_train_occupational_qualifications_and_skills(X) :- employment_contract(X).
% r0251 BLLD_45-2019.D21.K1.k (compiled)
must_foster_occupational_qualifications_and_skills(X) :- employment_contract(X).
% r0252 BLLD_45-2019.D21.K1.k (compiled)
must_upgrade_occupational_qualifications_and_skills(X) :- employment_contract(X).
% r0253 BLLD_45-2019.D21.K2 (compiled)
may_agree_in_writing_on_business_tech_secrets(X) :- employer(X), work_directly_related_to_business_tech_secrets(X).
% r0254 BLLD_45-2019.D21.K3 (compiled)
may_reduce_key_contents_of_employment_contract(X) :- both_parties(X), employees_in_agriculture_forestry_fishery_salt(X), depending_on_type_of_work(X).
% r0255 BLLD_45-2019.D21.K3 (compiled)
may_agree_terms_for_contract_affected_by_disasters(X) :- both_parties(X), employees_in_agriculture_forestry_fishery_salt(X), depending_on_type_of_work(X).
% r0256 BLLD_45-2019.D21.K4 (compiled)
prescribe_contents_of_employment_contract(X) :- government(X), employees_hired_as_director_in_state_enterprise(X).
% r0257 BLLD_45-2019.D22.K1 (compiled)
integral_part_of_employment_contract(X) :- employment_contract_annex(X).
% r0258 BLLD_45-2019.D22.K1 (compiled)
effective_as_employment_contract(X) :- employment_contract_annex(X).
% r0259 BLLD_45-2019.D22.K2 (compiled)
detail_provisions_of_employment_contract(X) :- employment_contract_annex(X).
% r0260 BLLD_45-2019.D22.K2 (compiled)
amend_provisions_of_employment_contract(X) :- employment_contract_annex(X).
% r0261 BLLD_45-2019.D22.K2 (compiled)
supplement_provisions_of_employment_contract(X) :- employment_contract_annex(X).
% r0262 BLLD_45-2019.D22.K2 (compiled)
forbidden_amend_term_of_employment_contract(X) :- employment_contract_annex(X).
% r0263 BLLD_45-2019.D22.K2 (compiled)
implemented(X) :- detail_provisions_of_employment_contract(X), lead_to_different_interpretation_of_contract(X), under_contents_of_employment_contract(X).
% r0264 BLLD_45-2019.D22.K2 (compiled)
must_specify_amended_supplemented_provisions(X) :- employment_contract_annex(X), amend_provisions_of_employment_contract(X).
% r0265 BLLD_45-2019.D22.K2 (compiled)
must_specify_amended_supplemented_provisions(X) :- employment_contract_annex(X), supplement_provisions_of_employment_contract(X).
% r0266 BLLD_45-2019.D22.K2 (compiled)
must_specify_effective_date(X) :- employment_contract_annex(X), amend_provisions_of_employment_contract(X).
% r0267 BLLD_45-2019.D22.K2 (compiled)
must_specify_effective_date(X) :- employment_contract_annex(X), supplement_provisions_of_employment_contract(X).
% r0268 BLLD_45-2019.D23 (compiled)
effective_from_date_of_conclusion(X) :- employment_contract(X), not have_agreement(X), not have_other_provisions(X).
% r0269 BLLD_45-2019.D24.K1 (compiled)
may_agree_probation_contents_in_employment_contract(X) :- employer_and_employee(X).
% r0270 BLLD_45-2019.D24.K1 (compiled)
may_agree_probation_by_entering_probation_contract(X) :- employer_and_employee(X).
% r0271 BLLD_45-2019.D24.K2 (compiled)
key_contents_include_probation_period(X) :- probation_contract(X).
% r0272 BLLD_45-2019.D24.K2 (compiled)
key_contents_include_prescribed_contents(X) :- probation_contract(X).
% r0273 BLLD_45-2019.D24.K3 (compiled)
not_applicable_probation(X) :- employee_entering_contract_under_one_month(X).
% r0274 BLLD_45-2019.D25 (compiled)
agree_on_probation_period(X) :- both_parties(X), based_on_nature_and_complexity_of_work(X).
% r0275 BLLD_45-2019.D25 (compiled)
may_probation_only_once(X) :- for_one_job(X).
% r0276 BLLD_45-2019.D25 (compiled)
ensure(X) :- probation_period(X).
% r0277 BLLD_45-2019.D25.K1 (compiled)
up_to_180_days(X) :- probation_period(X), for_enterprise_manager_work_under_law(X).
% r0278 BLLD_45-2019.D25.K2 (compiled)
up_to_60_days(X) :- probation_period(X), for_jobs_requiring_college_level_or_higher(X).
% r0279 BLLD_45-2019.D25.K3 (compiled)
up_to_30_days(X) :- probation_period(X), for_jobs_requiring_intermediate_level(X).
% r0280 BLLD_45-2019.D25.K3 (compiled)
up_to_30_days(X) :- probation_period(X), for_jobs_requiring_technical_workers(X).
% r0281 BLLD_45-2019.D25.K3 (compiled)
up_to_30_days(X) :- probation_period(X), for_jobs_requiring_professional_staff(X).
% r0282 BLLD_45-2019.D25.K4 (compiled)
up_to_6_working_days(X) :- probation_period(X), for_other_jobs(X).
% r0283 BLLD_45-2019.D26 (compiled)
agree_on_employee_wage(X) :- both_parties(X), during_probation_period(X).
% r0284 BLLD_45-2019.D26 (compiled)
must_at_least_85_percent_of_wage_of_that_job(X) :- employee_wage(X), during_probation_period(X).
% r0285 BLLD_45-2019.D27.K1 (compiled)
must_notify_probation_result(X) :- employer(X), end_of_probation_period(X).
% r0286 BLLD_45-2019.D27.K1 (compiled)
continue_implementing_employment_contract(X) :- employer(X), probation_meets_requirements(X), agree_probation_contents_in_employment_contract(X).
% r0287 BLLD_45-2019.D27.K1 (compiled)
must_conclude_employment_contract(X) :- employer(X), probation_meets_requirements(X), agree_probation_by_entering_probation_contract(X).
% r0288 BLLD_45-2019.D27.K1 (compiled)
terminate(X) :- -probation_meets_requirements(X).
% r0289 BLLD_45-2019.D27.K2 (compiled)
may_cancel(X) :- each_party(X), during_probation_period(X).
% r0290 BLLD_45-2019.D27.K2 (compiled)
may_neg_give_advance_notice(X) :- each_party(X), during_probation_period(X).
% r0291 BLLD_45-2019.D27.K2 (compiled)
may_neg_compensate(X) :- each_party(X), during_probation_period(X).
% r0292 BLLD_45-2019.D28 (compiled)
must_perform_work_under_employment_contract(X) :- employee_who_concluded_contract(X).
% r0293 BLLD_45-2019.D28 (compiled)
workplace_implemented(X) :- under_employment_contract(X), not have_other_agreement(X).
% r0294 BLLD_45-2019.D29.K1 (compiled)
may_temporarily_transfer_to_other_work(X) :- employer(X), face_unexpected_difficulties_or_business_needs(X).
% r0295 BLLD_45-2019.D29.K1 (compiled)
forbidden_exceed_60_cumulative_workdays_in_year(X) :- employer(X), face_unexpected_difficulties_or_business_needs(X).
% r0296 BLLD_45-2019.D29.K1 (compiled)
may_implemented(X) :- employer(X), transfer_to_other_work_over_60_days_in_year(X), agree_in_writing(X).
% r0297 BLLD_45-2019.D29.K1 (compiled)
specify_cases_of_transfer_for_business_needs(X) :- employer(X), in_internal_labor_regulations(X).
% r0298 BLLD_45-2019.D29.K2 (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), temporarily_transfer_to_other_work(X), applies_d29_k1(X).
% r0299 BLLD_45-2019.D29.K2 (compiled)
must_clearly_notify_temporary_period(X) :- employer(X), temporarily_transfer_to_other_work(X), applies_d29_k1(X).
% r0300 BLLD_45-2019.D29.K2 (compiled)
must_assign_work_suitable_to_health_and_gender(X) :- employer(X), temporarily_transfer_to_other_work(X), applies_d29_k1(X).
% r0301 BLLD_45-2019.D29.K3 (compiled)
receive_wage(X) :- employee(X), transfer_to_other_work(X), according_to_new_work(X).
% r0302 BLLD_45-2019.D29.K3 (compiled)
retain_former_job_wage(X) :- employee(X), transfer_to_other_work(X), lower_than_former_job_wage(X), within_30_working_days(X).
% r0303 BLLD_45-2019.D29.K3 (compiled)
must_at_least_85_percent_of_former_job_wage(X) :- new_work_wage(X), transfer_to_other_work(X).
% r0304 BLLD_45-2019.D29.K3 (compiled)
must_at_least_minimum_wage(X) :- new_work_wage(X), transfer_to_other_work(X).
% r0305 BLLD_45-2019.D29.K4 (compiled)
must_pay_work_stoppage_wage(X) :- employer(X), -agree_transfer_over_60_workdays_in_year(X), stop_working(X).
% r0306 BLLD_45-2019.D30.K1.a (compiled_child_or)
suspend_employment_contract_performance(X) :- perform_military_service(X).
% r0307 BLLD_45-2019.D30.K1.a (compiled_child_or)
suspend_employment_contract_performance(X) :- perform_militia_and_self_defense_duty(X).
% r0308 BLLD_45-2019.D30.K1.b (compiled_child_or)
suspend_employment_contract_performance(X) :- under_criminal_procedure_law(X), held_in_custody(X).
% r0309 BLLD_45-2019.D30.K1.b (compiled_child_or)
suspend_employment_contract_performance(X) :- under_criminal_procedure_law(X), temporarily_detained(X).
% r0310 BLLD_45-2019.D30.K1.c (compiled_child_or)
suspend_employment_contract_performance(X) :- sent_to_reform_school(X).
% r0311 BLLD_45-2019.D30.K1.c (compiled_child_or)
suspend_employment_contract_performance(X) :- sent_to_compulsory_detox_center(X).
% r0312 BLLD_45-2019.D30.K1.c (compiled_child_or)
suspend_employment_contract_performance(X) :- sent_to_compulsory_education_institution(X).
% r0313 BLLD_45-2019.D30.K1.d (compiled_child_or)
suspend_employment_contract_performance(X) :- pregnant(X), applies_d138(X).
% r0314 BLLD_45-2019.D30.K1.dd (compiled_child_or)
suspend_employment_contract_performance(X) :- appointed_manager_of_wholly_state_owned_llc(X).
% r0315 BLLD_45-2019.D30.K1.g (compiled_child_or)
suspend_employment_contract_performance(X) :- authorized(X), exercise_rights_over_capital_in_other_enterprise(X).
% r0316 BLLD_45-2019.D30.K1.h (compiled_child_or)
suspend_employment_contract_performance(X) :- agree_on_other_cases(X).
% r0317 BLLD_45-2019.D30.K1.e (compiled)
exercise_rights_of_state_capital_representative(X) :- employee(X), authorized(X).
% r0318 BLLD_45-2019.D30.K2 (compiled)
-receive_wage(X) :- employee(X), during_employment_contract_suspension(X), not have_agreement(X), not have_other_provisions(X).
% r0319 BLLD_45-2019.D30.K2 (compiled)
-receive_agreed_rights_and_benefits_in_contract(X) :- employee(X), during_employment_contract_suspension(X), not have_agreement(X), not have_other_provisions(X).
% r0320 BLLD_45-2019.D31 (compiled)
must_be_present_at_workplace(X) :- employee(X), within_15_days_from_contract_suspension_expiry(X), not have_agreement(X), not have_other_provisions(X).
% r0321 BLLD_45-2019.D31 (compiled)
must_reinstate_to_work_under_concluded_contract(X) :- employer(X), within_15_days_from_contract_suspension_expiry(X), have_remaining_term(X), not have_agreement(X), not have_other_provisions(X).
% r0322 BLLD_45-2019.D32.K1 (compiled)
part_time_employee(X) :- employee(X), have_shorter_working_time_than_normal(X).
% r0323 BLLD_45-2019.D32.K2 (compiled)
agree_on_part_time_work(X) :- employee(X), conclude_employment_contract(X).
% r0324 BLLD_45-2019.D32.K3 (compiled)
may_receive_wage(X) :- employee(X), work_part_time(X).
% r0325 BLLD_45-2019.D32.K3 (compiled)
equal_rights_obligations_with_full_time_employee(X) :- employee(X), work_part_time(X).
% r0326 BLLD_45-2019.D32.K3 (compiled)
equal_opportunity(X) :- employee(X), work_part_time(X).
% r0327 BLLD_45-2019.D32.K3 (compiled)
-discrimination_in_employment(X) :- employee(X), work_part_time(X).
% r0328 BLLD_45-2019.D32.K3 (compiled)
ensure_occupational_safety_and_health(X) :- employee(X), work_part_time(X).
% r0329 BLLD_45-2019.D33.K1 (compiled)
must_notify_at_least_3_working_days_on_amendment(X) :- either_party(X), during_employment_contract_performance(X), request_amend_employment_contract_contents(X).
% r0330 BLLD_45-2019.D33.K1 (compiled)
must_notify_at_least_3_working_days_on_amendment(X) :- either_party(X), during_employment_contract_performance(X), request_supplement_employment_contract_contents(X).
% r0331 BLLD_45-2019.D33.K2 (compiled)
amend_supplement_contract_contents_by(X) :- reach_agreement(X).
% r0332 BLLD_45-2019.D33.K3 (compiled)
continue_implementing_employment_contract(X) :- both_parties(X), -agree_on_contract_amendment_and_supplement(X).
% r0333 BLLD_45-2019.D34.K1 (compiled)
terminate_employment_contract(X) :- expire(X), not blocked(r0333, X).
% r0334 BLLD_45-2019.D34.K2 (compiled)
terminate_employment_contract(X) :- complete_work_under_employment_contract(X).
% r0335 BLLD_45-2019.D34.K3 (compiled)
terminate_employment_contract(X) :- agree_to_terminate_employment_contract(X).
% r0336 BLLD_45-2019.D34.K4 (compiled)
terminate_employment_contract(X) :- sentenced_to_imprisonment(X), -granted_suspended_sentence(X).
% r0337 BLLD_45-2019.D34.K4 (compiled)
terminate_employment_contract(X) :- sentenced_to_imprisonment(X), -released_under_criminal_procedure_code_328_5(X).
% r0338 BLLD_45-2019.D34.K4 (compiled)
terminate_employment_contract(X) :- sentenced_to_death(X).
% r0339 BLLD_45-2019.D34.K4 (compiled)
terminate_employment_contract(X) :- banned_from_work_in_employment_contract(X), under_effective_court_judgment_or_decision(X).
% r0340 BLLD_45-2019.D34.K5 (compiled)
terminate_employment_contract(X) :- work(X), in_vietnam(X), expelled(X), under_effective_court_judgment_or_decision(X).
% r0341 BLLD_45-2019.D34.K5 (compiled)
terminate_employment_contract(X) :- work(X), in_vietnam(X), expelled(X), under_decision_of_competent_state_agency(X).
% r0342 BLLD_45-2019.D34.K6 (compiled)
terminate_employment_contract(X) :- die(X).
% r0343 BLLD_45-2019.D34.K6 (compiled)
terminate_employment_contract(X) :- court_declared_loss_of_civil_act_capacity(X).
% r0344 BLLD_45-2019.D34.K6 (compiled)
terminate_employment_contract(X) :- court_declared_missing(X).
% r0345 BLLD_45-2019.D34.K6 (compiled)
terminate_employment_contract(X) :- court_declared_dead(X).
% r0346 BLLD_45-2019.D34.K7 (compiled)
terminate_employment_contract(X) :- pass_away(X).
% r0347 BLLD_45-2019.D34.K7 (compiled)
terminate_employment_contract(X) :- court_declared_loss_of_civil_act_capacity(X).
% r0348 BLLD_45-2019.D34.K7 (compiled)
terminate_employment_contract(X) :- court_declared_missing(X).
% r0349 BLLD_45-2019.D34.K7 (compiled)
terminate_employment_contract(X) :- court_declared_dead(X).
% r0350 BLLD_45-2019.D34.K7 (compiled)
terminate_employment_contract(X) :- cease_operations(X).
% r0351 BLLD_45-2019.D34.K7 (compiled)
terminate_employment_contract(X) :- notified_by_provincial_business_registry(X).
% r0352 BLLD_45-2019.D34.K8 (compiled)
terminate_employment_contract(X) :- disciplined_by_dismissal(X).
% r0353 BLLD_45-2019.D34.K9 (compiled)
terminate_employment_contract(X) :- unilaterally_terminate_employment_contract(X), applies_d35(X).
% r0354 BLLD_45-2019.D34.K10 (compiled)
terminate_employment_contract(X) :- unilaterally_terminate_employment_contract(X), applies_d36(X).
% r0355 BLLD_45-2019.D34.K11 (compiled)
terminate_employment_contract(X) :- lay_off(X), applies_d42(X).
% r0356 BLLD_45-2019.D34.K11 (compiled)
terminate_employment_contract(X) :- lay_off(X), applies_d43(X).
% r0357 BLLD_45-2019.D34.K12 (compiled)
terminate_employment_contract(X) :- cease_to_be_effective(X), foreign_worker_in_vietnam(X), applies_d156(X).
% r0358 BLLD_45-2019.D34.K13 (compiled)
terminate_employment_contract(X) :- agree_probation_contents_in_employment_contract(X), -probation_meets_requirements(X).
% r0359 BLLD_45-2019.D34.K13 (compiled)
terminate_employment_contract(X) :- agree_probation_contents_in_employment_contract(X), cancel_probation_agreement(X).
% r0360 BLLD_45-2019.D35.K1 (compiled)
may_unilaterally_terminate_employment_contract(X) :- employee(X), not blocked(r0360, X).
% r0361 BLLD_45-2019.D35.K1 (compiled)
must_give_advance_notice(X) :- employee(X), not blocked(r0361, X).
% r0362 BLLD_45-2019.D35.K1.a (compiled)
must_at_least_45_days(X) :- employee(X), work_under_indefinite_term_employment_contract(X), not blocked(r0362, X).
% r0363 BLLD_45-2019.D35.K1.b (compiled)
must_at_least_30_days(X) :- employee(X), work_under_definite_term_contract_12_to_36_months(X), not blocked(r0363, X).
% r0364 BLLD_45-2019.D35.K1.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employee(X), work(X), under_definite_term_contract_under_12_months(X), not blocked(r0364, X).
% r0365 BLLD_45-2019.D35.K1.d (compiled)
implemented(X) :- advance_notice_period(X), for_specific_industries_occupations_and_jobs(X), as_prescribed_by_government(X), not blocked(r0365, X).
% r0366 BLLD_45-2019.D35.K2.a (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), -assigned_to_agreed_job_and_workplace(X), not blocked(r0366, X).
% r0367 BLLD_45-2019.D35.K2.a (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), -ensured_agreed_working_conditions(X), not blocked(r0367, X).
% r0368 BLLD_45-2019.D35.K2.b (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), -receive_full_wage(X), not blocked(r0368, X).
% r0369 BLLD_45-2019.D35.K2.b (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), -receive_wage_on_time(X), not blocked(r0369, X).
% r0370 BLLD_45-2019.D35.K2.c (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), mistreat_employee(X).
% r0371 BLLD_45-2019.D35.K2.c (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), beat(X).
% r0372 BLLD_45-2019.D35.K2.c (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), insult(X).
% r0373 BLLD_45-2019.D35.K2.c (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), affect_health_dignity_or_honor(X).
% r0374 BLLD_45-2019.D35.K2.c (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), forced_labor(X).
% r0375 BLLD_45-2019.D35.K2.d (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), sexual_harassment(X), at_workplace(X).
% r0376 BLLD_45-2019.D35.K2.dd (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), pregnant(X), leave_work(X), applies_d138_k1(X).
% r0377 BLLD_45-2019.D35.K2.e (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), reach_retirement_age(X), applies_d169(X), not have_other_agreement(X).
% r0378 BLLD_45-2019.D35.K2.g (compiled_child_or)
may_unilaterally_terminate_without_advance_notice(X) :- employee(X), provide_false_info(X), affect_employment_contract_performance(X), applies_d16_k1(X).
% r0379 BLLD_45-2019.D36.K1.a (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -regularly_complete_work_under_contract(X), determined(X), under_employers_work_evaluation_criteria(X), not blocked(r0379, X).
% r0380 BLLD_45-2019.D36.K1.b (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -working_capacity_recovers(X), treated_12_months_under_indefinite_contract(X), suffer_illness(X), not blocked(r0380, X).
% r0381 BLLD_45-2019.D36.K1.b (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -working_capacity_recovers(X), treated_12_months_under_indefinite_contract(X), suffer_accident(X), not blocked(r0381, X).
% r0382 BLLD_45-2019.D36.K1.b (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -working_capacity_recovers(X), treated_6_months_under_contract_12_to_36_months(X), suffer_illness(X), not blocked(r0382, X).
% r0383 BLLD_45-2019.D36.K1.b (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -working_capacity_recovers(X), treated_6_months_under_contract_12_to_36_months(X), suffer_accident(X), not blocked(r0383, X).
% r0384 BLLD_45-2019.D36.K1.b (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -working_capacity_recovers(X), treated_over_half_contract_term_under_12_months(X), suffer_illness(X), not blocked(r0384, X).
% r0385 BLLD_45-2019.D36.K1.b (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -working_capacity_recovers(X), treated_over_half_contract_term_under_12_months(X), suffer_accident(X), not blocked(r0385, X).
% r0386 BLLD_45-2019.D36.K1.c (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), take_all_remedial_measures(X), forced_to_reduce_jobs(X), natural_disaster(X), not blocked(r0386, X).
% r0387 BLLD_45-2019.D36.K1.c (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), take_all_remedial_measures(X), forced_to_reduce_jobs(X), fire(X), not blocked(r0387, X).
% r0388 BLLD_45-2019.D36.K1.c (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), take_all_remedial_measures(X), forced_to_reduce_jobs(X), dangerous_epidemic(X), not blocked(r0388, X).
% r0389 BLLD_45-2019.D36.K1.c (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), take_all_remedial_measures(X), forced_to_reduce_jobs(X), enemy_sabotage(X), not blocked(r0389, X).
% r0390 BLLD_45-2019.D36.K1.c (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), take_all_remedial_measures(X), forced_to_reduce_jobs(X), relocate_or_scale_down_at_state_request(X), not blocked(r0390, X).
% r0391 BLLD_45-2019.D36.K1.d (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), -be_present(X), at_workplace(X), after_time_limit(X), applies_d31(X), not blocked(r0391, X).
% r0392 BLLD_45-2019.D36.K1.dd (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), reach_retirement_age(X), applies_d169(X), not have_other_agreement(X), not blocked(r0392, X).
% r0393 BLLD_45-2019.D36.K1.e (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), arbitrarily_abandon_work(X), -have_justifiable_reason(X), at_least_5_consecutive_working_days(X), not blocked(r0393, X).
% r0394 BLLD_45-2019.D36.K1.g (compiled_child_or)
may_unilaterally_terminate_employment_contract(X) :- employer(X), provide_untruthful_info(X), conclude_employment_contract(X), affect_employee_recruitment(X), applies_d16_k2(X), not blocked(r0394, X).
% r0395 BLLD_45-2019.D36.K1 (compiled)
consider(X) :- employer(X), health_recovers(X), not blocked(r0395, X).
% r0396 BLLD_45-2019.D36.K1 (compiled)
continue_entering_into_employment_contract(X) :- employer(X), health_recovers(X), not blocked(r0396, X).
% r0397 BLLD_45-2019.D36.K1.a (compiled)
issue_work_completion_assessment_regulations(X) :- employer(X), not blocked(r0397, X).
% r0398 BLLD_45-2019.D36.K1.a (compiled)
must_consult_grassroots_employee_representative_org(X) :- employer(X), has_grassroots_employee_representative_org(X), not blocked(r0398, X).
% r0399 BLLD_45-2019.D36.K2.a (compiled)
must_at_least_45_days(X) :- employer(X), indefinite_term_contract(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_a(X).
% r0400 BLLD_45-2019.D36.K2.a (compiled)
must_at_least_45_days(X) :- employer(X), indefinite_term_contract(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_b(X).
% r0401 BLLD_45-2019.D36.K2.a (compiled)
must_at_least_45_days(X) :- employer(X), indefinite_term_contract(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_c(X).
% r0402 BLLD_45-2019.D36.K2.a (compiled)
must_at_least_45_days(X) :- employer(X), indefinite_term_contract(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_dd(X).
% r0403 BLLD_45-2019.D36.K2.a (compiled)
must_at_least_45_days(X) :- employer(X), indefinite_term_contract(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_g(X).
% r0404 BLLD_45-2019.D36.K2.b (compiled)
must_at_least_30_days(X) :- employer(X), definite_term_contract_from_12_to_36_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_a(X).
% r0405 BLLD_45-2019.D36.K2.b (compiled)
must_at_least_30_days(X) :- employer(X), definite_term_contract_from_12_to_36_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_b(X).
% r0406 BLLD_45-2019.D36.K2.b (compiled)
must_at_least_30_days(X) :- employer(X), definite_term_contract_from_12_to_36_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_c(X).
% r0407 BLLD_45-2019.D36.K2.b (compiled)
must_at_least_30_days(X) :- employer(X), definite_term_contract_from_12_to_36_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_dd(X).
% r0408 BLLD_45-2019.D36.K2.b (compiled)
must_at_least_30_days(X) :- employer(X), definite_term_contract_from_12_to_36_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_g(X).
% r0409 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), definite_term_contract_under_12_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_a(X).
% r0410 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), definite_term_contract_under_12_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_b(X).
% r0411 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), definite_term_contract_under_12_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_c(X).
% r0412 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), definite_term_contract_under_12_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_dd(X).
% r0413 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), definite_term_contract_under_12_months(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_g(X).
% r0414 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), applies_d36_k1_b(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_a(X).
% r0415 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), applies_d36_k1_b(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_b(X).
% r0416 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), applies_d36_k1_b(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_c(X).
% r0417 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), applies_d36_k1_b(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_dd(X).
% r0418 BLLD_45-2019.D36.K2.c (compiled)
must_notify_at_least_3_working_days_in_advance(X) :- employer(X), applies_d36_k1_b(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_g(X).
% r0419 BLLD_45-2019.D36.K2.d (compiled)
advance_notice_period_implemented(X) :- for_specific_industries_occupations_and_jobs(X), as_prescribed_by_government(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_a(X).
% r0420 BLLD_45-2019.D36.K2.d (compiled)
advance_notice_period_implemented(X) :- for_specific_industries_occupations_and_jobs(X), as_prescribed_by_government(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_b(X).
% r0421 BLLD_45-2019.D36.K2.d (compiled)
advance_notice_period_implemented(X) :- for_specific_industries_occupations_and_jobs(X), as_prescribed_by_government(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_c(X).
% r0422 BLLD_45-2019.D36.K2.d (compiled)
advance_notice_period_implemented(X) :- for_specific_industries_occupations_and_jobs(X), as_prescribed_by_government(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_dd(X).
% r0423 BLLD_45-2019.D36.K2.d (compiled)
advance_notice_period_implemented(X) :- for_specific_industries_occupations_and_jobs(X), as_prescribed_by_government(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_g(X).
% r0424 BLLD_45-2019.D36.K3 (compiled)
may_neg_notify_in_advance(X) :- employer(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_d(X).
% r0425 BLLD_45-2019.D36.K3 (compiled)
may_neg_notify_in_advance(X) :- employer(X), unilaterally_terminate_employment_contract(X), applies_d36_k1_e(X).
% r0426 BLLD_45-2019.D37.K1 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), suffer_illness(X), not blocked(r0426, X).
% r0427 BLLD_45-2019.D37.K1 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), treated_for_accident_or_occupational_disease(X), not blocked(r0427, X).
% r0428 BLLD_45-2019.D37.K2 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), take_paid_annual_leave(X).
% r0429 BLLD_45-2019.D37.K2 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), take_personal_leave(X).
% r0430 BLLD_45-2019.D37.K2 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), take_other_leave_agreed_by_employer(X).
% r0431 BLLD_45-2019.D37.K3 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), pregnant(X).
% r0432 BLLD_45-2019.D37.K3 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), on_maternity_leave(X).
% r0433 BLLD_45-2019.D37.K3 (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), raise_child_under_12_months(X).
% r0434 BLLD_45-2019.D38 (compiled)
may_cancel_unilateral_contract_termination(X) :- each_party(X), advance_notice_period_expires(X).
% r0435 BLLD_45-2019.D38 (compiled)
must_notify_in_writing(X) :- each_party(X), advance_notice_period_expires(X).
% r0436 BLLD_45-2019.D38 (compiled)
must_agreed_by_other_party(X) :- each_party(X), advance_notice_period_expires(X).
% r0437 BLLD_45-2019.D39 (compiled)
illegal_unilateral_contract_termination(X) :- terminate_contract_against_regulations(X).
% r0438 BLLD_45-2019.D40.K1 (compiled)
-receive_severance_allowance(X) :- employee(X).
% r0439 BLLD_45-2019.D40.K2 (compiled)
must_compensate_half_month_salary_under_contract(X) :- employee(X).
% r0440 BLLD_45-2019.D40.K2 (compiled)
must_compensate_wage_for_unnotified_days(X) :- employee(X).
% r0441 BLLD_45-2019.D40.K3 (compiled)
must_reimburse_training_costs(X) :- employee(X).
% r0442 BLLD_45-2019.D41.K1 (compiled)
must_reinstate_to_work_under_concluded_contract(X) :- employer(X).
% r0443 BLLD_45-2019.D41.K1 (compiled)
must_pay_additional_at_least_2_months_wage(X) :- employer(X).
% r0444 BLLD_45-2019.D41.K1 (compiled)
must_pay_wage(X) :- employer(X), during_days_employee_prevented_from_working(X).
% r0445 BLLD_45-2019.D41.K1 (compiled)
must_pay_insurance_contributions(X) :- employer(X), during_days_employee_prevented_from_working(X).
% r0446 BLLD_45-2019.D41.K1 (compiled)
refund_amounts(X) :- employee(X), reinstated_to_work(X), receive_from(X).
% r0447 BLLD_45-2019.D41.K1 (compiled)
agree(X) :- both_parties(X), -position_or_job_in_contract_remains(X), still_wishes_to_work(X).
% r0448 BLLD_45-2019.D41.K1 (compiled)
amend_employment_contract(X) :- both_parties(X), -position_or_job_in_contract_remains(X), still_wishes_to_work(X).
% r0449 BLLD_45-2019.D41.K1 (compiled)
supplement_employment_contract(X) :- both_parties(X), -position_or_job_in_contract_remains(X), still_wishes_to_work(X).
% r0450 BLLD_45-2019.D41.K1 (compiled)
must_pay_wage_for_unnotified_days(X) :- employer(X), violate_advance_notice_period_regulations(X), applies_d36_k2(X).
% r0451 BLLD_45-2019.D41.K2 (compiled)
must_pay_severance_allowance(X) :- employer(X), -wish_to_continue_working(X).
% r0452 BLLD_45-2019.D41.K2 (compiled)
must_terminate_employment_contract(X) :- employer(X), -wish_to_continue_working(X).
% r0453 BLLD_45-2019.D41.K3 (compiled)
must_pay_prescribed_amount_and_severance_allowance(X) :- employer(X), -wish_to_reinstate(X), consent(X).
% r0454 BLLD_45-2019.D41.K3 (compiled)
agree_on_additional_compensation(X) :- both_parties(X), -wish_to_reinstate(X), consent(X).
% r0455 BLLD_45-2019.D41.K3 (compiled)
at_least_2_months_wage_under_employment_contract(X) :- additional_compensation_amount(X), -wish_to_reinstate(X), consent(X).
% r0456 BLLD_45-2019.D41.K3 (compiled)
terminate_employment_contract(X) :- both_parties(X), -wish_to_reinstate(X), consent(X).
% r0457 BLLD_45-2019.D42.K1.a (compiled_child_or)
structural_or_technological_change(X) :- change_in_organizational_structure(X).
% r0458 BLLD_45-2019.D42.K1.a (compiled_child_or)
structural_or_technological_change(X) :- reorganize_labor(X).
% r0459 BLLD_45-2019.D42.K1.b (compiled_child_or)
structural_or_technological_change(X) :- change_process_technology_machinery_equipment(X).
% r0460 BLLD_45-2019.D42.K1.c (compiled_child_or)
structural_or_technological_change(X) :- change_product(X).
% r0461 BLLD_45-2019.D42.K1.c (compiled_child_or)
structural_or_technological_change(X) :- change_product_structure(X).
% r0462 BLLD_45-2019.D42.K2.a (compiled_child_or)
economic_reasons(X) :- economic_crisis(X).
% r0463 BLLD_45-2019.D42.K2.a (compiled_child_or)
economic_reasons(X) :- economic_recession(X).
% r0464 BLLD_45-2019.D42.K2.b (compiled_child_or)
economic_reasons(X) :- implement_state_policies_and_laws(X), economic_restructuring(X).
% r0465 BLLD_45-2019.D42.K2.b (compiled_child_or)
economic_reasons(X) :- implement_state_policies_and_laws(X), implement_international_commitments(X).
% r0466 BLLD_45-2019.D42.K3 (compiled)
must_develop_labor_utilization_plan(X) :- employer(X), structural_or_technological_change(X), affect_employment_of_many_employees(X).
% r0467 BLLD_45-2019.D42.K3 (compiled)
must_implement_labor_utilization_plan(X) :- employer(X), structural_or_technological_change(X), affect_employment_of_many_employees(X).
% r0468 BLLD_45-2019.D42.K3 (compiled)
must_prioritize_retraining(X) :- employer(X), structural_or_technological_change(X), affect_employment_of_many_employees(X), have_new_workplace(X).
% r0469 BLLD_45-2019.D42.K3 (compiled)
must_continue_to_employ(X) :- employer(X), structural_or_technological_change(X), affect_employment_of_many_employees(X), have_new_workplace(X).
% r0470 BLLD_45-2019.D42.K4 (compiled)
must_develop_labor_utilization_plan(X) :- employer(X), economic_reasons(X), at_risk_of_job_loss(X), cease_employment(X).
% r0471 BLLD_45-2019.D42.K4 (compiled)
must_implement_labor_utilization_plan(X) :- employer(X), economic_reasons(X), at_risk_of_job_loss(X), cease_employment(X).
% r0472 BLLD_45-2019.D42.K5 (compiled)
must_pay_job_loss_allowance(X) :- employer(X), -provide_employment(X), lay_off(X).
% r0473 BLLD_45-2019.D42.K6 (compiled)
may_lay_off(X) :- employer(X), exchange_opinions_with_grassroots_rep_org(X), notify_provincial_peoples_committee_30_days(X), applies_d42(X).
% r0474 BLLD_45-2019.D43.K1 (compiled)
must_develop_labor_utilization_plan(X) :- employer(X), enterprise_restructuring_or_asset_transfer(X), affect_employment_of_many_employees(X).
% r0475 BLLD_45-2019.D43.K2 (compiled)
must_implement_labor_utilization_plan(X) :- current_and_succeeding_employers(X).
% r0476 BLLD_45-2019.D43.K3 (compiled)
may_receive_job_loss_allowance(X) :- employee(X), lay_off(X).
% r0477 BLLD_45-2019.D44.K1.a (compiled)
must_number_and_list_of_retained_employees(X) :- labor_utilization_plan(X).
% r0478 BLLD_45-2019.D44.K1.a (compiled)
must_number_and_list_of_retrained_employees(X) :- labor_utilization_plan(X).
% r0479 BLLD_45-2019.D44.K1.a (compiled)
must_number_and_list_of_employees_moved_to_part_time(X) :- labor_utilization_plan(X).
% r0480 BLLD_45-2019.D44.K1.b (compiled)
must_number_and_list_of_retiring_employees(X) :- labor_utilization_plan(X).
% r0481 BLLD_45-2019.D44.K1.c (compiled)
must_number_and_list_of_terminated_employees(X) :- labor_utilization_plan(X).
% r0482 BLLD_45-2019.D44.K1.d (compiled)
must_rights_and_obligations_in_plan_implementation(X) :- labor_utilization_plan(X).
% r0483 BLLD_45-2019.D44.K1.dd (compiled)
must_measures_and_financial_resources_for_plan(X) :- labor_utilization_plan(X).
% r0484 BLLD_45-2019.D44.K2 (compiled)
must_exchange_opinions_with_grassroots_rep_org(X) :- employer(X), develop_labor_utilization_plan(X), has_grassroots_employee_representative_org(X).
% r0485 BLLD_45-2019.D44.K2 (compiled)
must_publicly_notify_within_15_days_of_approval(X) :- labor_utilization_plan(X).
% r0486 BLLD_45-2019.D45.K1 (compiled)
must_notify_in_writing_of_contract_termination(X) :- employer(X), terminate(X), not blocked(r0486, X).
% r0487 BLLD_45-2019.D45.K2 (compiled)
calculated_from_operation_cessation_notice_time(X) :- employment_contract_termination_time(X), cease_operations(X).
% r0488 BLLD_45-2019.D45.K2 (compiled)
calculated_from_notice_issuance_date(X) :- employment_contract_termination_time(X), notified_by_provincial_business_registry(X), applies_d34_k7(X).
% r0489 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k1(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0489, X).
% r0490 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k2(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0490, X).
% r0491 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k3(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0491, X).
% r0492 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k4(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0492, X).
% r0493 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k6(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0493, X).
% r0494 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k7(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0494, X).
% r0495 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k9(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0495, X).
% r0496 BLLD_45-2019.D46.K1 (compiled)
must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), terminate(X), applies_d34_k10(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0496, X).
% r0497 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k1(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0497, X).
% r0498 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k2(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0498, X).
% r0499 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k3(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0499, X).
% r0500 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k4(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0500, X).
% r0501 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k6(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0501, X).
% r0502 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k7(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0502, X).
% r0503 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k9(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0503, X).
% r0504 BLLD_45-2019.D46.K1 (compiled)
receive_half_month_salary_per_working_year(X) :- employee(X), terminate(X), applies_d34_k10(X), not eligible_for_pension_under_social_insurance_law(X), not case_specified_in(X), not blocked(r0504, X).
% r0506 BLLD_45-2019.D46.K3 (compiled)
average_contract_wage_of_6_consecutive_months(X) :- wage_to_calculate_severance_allowance(X).
% r0507 BLLD_45-2019.D47.K1 (compiled)
pay_job_loss_allowance(X) :- employer(X), work_regularly_for_at_least_12_months(X), lose_job(X), applies_d34_k11(X).
% r0508 BLLD_45-2019.D47.K1 (compiled)
pay_one_month_salary_per_working_year(X) :- employer(X), work_regularly_for_at_least_12_months(X), lose_job(X), applies_d34_k11(X).
% r0509 BLLD_45-2019.D47.K1 (compiled)
at_least_2_months_wage(X) :- job_loss_allowance(X), work_regularly_for_at_least_12_months(X), lose_job(X), applies_d34_k11(X).
% r0511 BLLD_45-2019.D47.K3 (compiled)
average_contract_wage_of_6_months_before_job_loss(X) :- wage_to_calculate_job_loss_allowance(X).
% r0512 BLLD_45-2019.D48.K1.a (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), -individual(X), cease_operations(X).
% r0513 BLLD_45-2019.D48.K1.b (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), change(X).
% r0514 BLLD_45-2019.D48.K1.b (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), economic_reasons(X).
% r0515 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), divide(X).
% r0516 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), separate(X).
% r0517 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), consolidate(X).
% r0518 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), merge(X).
% r0519 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), sell(X).
% r0520 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), lease(X).
% r0521 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), convert_enterprise_type(X).
% r0522 BLLD_45-2019.D48.K1.c (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), transfer_enterprise_or_cooperative_assets(X).
% r0523 BLLD_45-2019.D48.K1.d (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), natural_disaster(X).
% r0524 BLLD_45-2019.D48.K1.d (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), fire(X).
% r0525 BLLD_45-2019.D48.K1.d (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), enemy_sabotage(X).
% r0526 BLLD_45-2019.D48.K1.d (compiled_child_or)
must_settle_all_payments_related_to_parties_interests(X) :- both_parties(X), within_14_working_days_from_contract_termination(X), dangerous_epidemic(X).
% r0529 BLLD_45-2019.D48.K2 (compiled)
prioritize_payment_of_wages_and_benefits(X) :- employee(X), cease_operations(X).
% r0530 BLLD_45-2019.D48.K2 (compiled)
prioritize_payment_of_wages_and_benefits(X) :- employee(X), dissolve(X).
% r0531 BLLD_45-2019.D48.K2 (compiled)
prioritize_payment_of_wages_and_benefits(X) :- employee(X), bankrupt(X).
% r0532 BLLD_45-2019.D48.K3.a (compiled)
must_complete_insurance_confirmation_procedures(X) :- employer(X).
% r0533 BLLD_45-2019.D48.K3.a (compiled)
must_return_other_original_documents(X) :- employer(X), retain_from(X).
% r0534 BLLD_45-2019.D48.K3.b (compiled)
must_provide_copies_of_working_process_documents(X) :- employer(X), request(X).
% r0535 BLLD_45-2019.D48.K3.b (compiled)
must_pay_document_copying_and_sending_costs(X) :- employer(X).
% r0536 BLLD_45-2019.D49.K1.a (compiled_child_or)
wholly_invalid(X) :- employment_contract(X), violate_law(X).
% r0537 BLLD_45-2019.D49.K1.b (compiled_child_or)
wholly_invalid(X) :- employment_contract(X), applies_d15_k1(X), -within_authority(X).
% r0538 BLLD_45-2019.D49.K1.b (compiled_child_or)
wholly_invalid(X) :- employment_contract(X), applies_d15_k1(X), violate_employment_contract_conclusion_principles(X).
% r0539 BLLD_45-2019.D49.K1.c (compiled_child_or)
wholly_invalid(X) :- employment_contract(X), banned_by_law(X).
% r0540 BLLD_45-2019.D49.K2 (compiled)
partially_invalid(X) :- employment_contract(X), violate_law(X), -affect_remaining_parts_of_contract(X).
% r0541 BLLD_45-2019.D51.K1.a (compiled)
settle_rights_obligations_and_interests(X) :- both_parties(X), under_applicable_collective_bargaining_agreement(X), partially_invalid(X).
% r0542 BLLD_45-2019.D51.K1.a (compiled)
implement_rights_obligations_and_interests(X) :- both_parties(X), -have_collective_bargaining_agreement(X), under_provisions_of_law(X), partially_invalid(X).
% r0543 BLLD_45-2019.D51.K1.b (compiled)
amend_invalid_part_of_employment_contract(X) :- both_parties(X), partially_invalid(X).
% r0544 BLLD_45-2019.D51.K1.b (compiled)
supplement_invalid_part_of_employment_contract(X) :- both_parties(X), partially_invalid(X).
% r0545 BLLD_45-2019.D51.K1.b (compiled)
conform_to(X) :- invalid_part_of_employment_contract(X), partially_invalid(X).
% r0546 BLLD_45-2019.D51.K2 (compiled)
settle_rights_obligations_and_interests(X) :- employee(X), wholly_invalid(X), under_provisions_of_law(X).
% r0547 BLLD_45-2019.D51.K2 (compiled)
sign_again(X) :- both_parties(X), wholly_invalid(X), sign_beyond_authority(X).
% r0548 BLLD_45-2019.D52.K1 (compiled)
labor_subleasing(X) :- enter_contract_with_subleasing_enterprise(X), transferred_to_work(X), under_direction_of_another_employer(X), maintain_relation_with_contracting_employer(X).
% r0549 BLLD_45-2019.D52.K2 (compiled)
conditional_business_line(X) :- labor_subleasing(X).
% r0550 BLLD_45-2019.D52.K2 (compiled)
may_conducted_by_licensed_subleasing_enterprise(X) :- labor_subleasing(X).
% r0551 BLLD_45-2019.D52.K2 (compiled)
may_apply_to_certain_jobs(X) :- labor_subleasing(X).
% r0553 BLLD_45-2019.D53.K2.a (compiled_child_or)
may_use_subleased_labor(X) :- subleasing_hiring_party(X), temporarily_meet_sudden_labor_demand_increase(X), for_a_certain_period_of_time(X).
% r0554 BLLD_45-2019.D53.K2.b (compiled_child_or)
may_use_subleased_labor(X) :- subleasing_hiring_party(X), replace_during_maternity_leave(X).
% r0555 BLLD_45-2019.D53.K2.b (compiled_child_or)
may_use_subleased_labor(X) :- subleasing_hiring_party(X), replace_during_occupational_accident(X).
% r0556 BLLD_45-2019.D53.K2.b (compiled_child_or)
may_use_subleased_labor(X) :- subleasing_hiring_party(X), replace_during_occupational_disease(X).
% r0557 BLLD_45-2019.D53.K2.b (compiled_child_or)
may_use_subleased_labor(X) :- subleasing_hiring_party(X), replace_during_performance_of_civic_duties(X).
% r0558 BLLD_45-2019.D53.K2.c (compiled_child_or)
may_use_subleased_labor(X) :- subleasing_hiring_party(X), need_highly_skilled_labor(X).
% r0559 BLLD_45-2019.D53.K3.a (compiled_child_or)
forbidden_use_subleased_labor(X) :- subleasing_hiring_party(X), replace_employees_exercising_right_to_strike(X).
% r0560 BLLD_45-2019.D53.K3.a (compiled_child_or)
forbidden_use_subleased_labor(X) :- subleasing_hiring_party(X), replace_employees_in_labor_dispute_settlement(X).
% r0561 BLLD_45-2019.D53.K3.b (compiled_child_or)
forbidden_use_subleased_labor(X) :- subleasing_hiring_party(X), -agree_on_subleased_labor_accident_compensation(X).
% r0562 BLLD_45-2019.D53.K3.c (compiled_child_or)
forbidden_use_subleased_labor(X) :- subleasing_hiring_party(X), replace_workers_laid_off_due_to_restructuring(X).
% r0563 BLLD_45-2019.D53.K4 (compiled)
forbidden_transfer_to_another_employer(X) :- subleasing_hiring_party(X).
% r0564 BLLD_45-2019.D53.K4 (compiled)
forbidden_use_subleased_labor_from_unlicensed_enterprise(X) :- subleasing_hiring_party(X).
% r0565 BLLD_45-2019.D54.K1 (compiled)
must_make_escrow_deposit(X) :- labor_subleasing_enterprise(X).
% r0566 BLLD_45-2019.D54.K1 (compiled)
must_granted_labor_sublease_license(X) :- labor_subleasing_enterprise(X).
% r0567 BLLD_45-2019.D55.K1 (compiled)
must_enter_into_written_labor_sublease_contract(X) :- subleasing_enterprise_and_hiring_party(X).
% r0568 BLLD_45-2019.D55.K1 (compiled)
made_in_two_copies(X) :- labor_sublease_contract(X).
% r0569 BLLD_45-2019.D55.K1 (compiled)
retain_one_copy(X) :- each_party(X).
% r0570 BLLD_45-2019.D55.K2.a (compiled)
workplace_job_and_subleased_worker_requirements(X) :- labor_sublease_contract(X).
% r0571 BLLD_45-2019.D55.K2.b (compiled)
labor_sublease_term(X) :- labor_sublease_contract(X).
% r0572 BLLD_45-2019.D55.K2.b (compiled)
work_start_time_of_subleased_worker(X) :- labor_sublease_contract(X).
% r0573 BLLD_45-2019.D55.K2.c (compiled)
working_rest_hours_and_safety_health_conditions(X) :- labor_sublease_contract(X).
% r0574 BLLD_45-2019.D55.K2.d (compiled)
compensation_liability(X) :- labor_sublease_contract(X).
% r0575 BLLD_45-2019.D55.K2.dd (compiled)
obligations_of_each_party(X) :- labor_sublease_contract(X).
% r0576 BLLD_45-2019.D55.K3 (compiled)
forbidden_lower_employee_rights_than_employment_contract(X) :- labor_sublease_contract(X).
% r0577 BLLD_45-2019.D56.K1 (compiled)
must_provide_qualified_employee_to_hiring_party(X) :- labor_subleasing_enterprise(X).
% r0578 BLLD_45-2019.D56.K2 (compiled)
must_notify_labor_sublease_contract_contents(X) :- labor_subleasing_enterprise(X).
% r0579 BLLD_45-2019.D56.K3 (compiled)
must_notify_employee_curriculum_vitae(X) :- labor_subleasing_enterprise(X).
% r0580 BLLD_45-2019.D56.K3 (compiled)
must_notify_employee_requirements(X) :- labor_subleasing_enterprise(X).
% r0581 BLLD_45-2019.D56.K4 (compiled)
must_ensure_equal_pay_for_subleased_employee(X) :- labor_subleasing_enterprise(X).
% r0582 BLLD_45-2019.D56.K5 (compiled)
must_record_subleased_labor_and_hiring_party(X) :- labor_subleasing_enterprise(X).
% r0583 BLLD_45-2019.D56.K5 (compiled)
must_periodically_report_to_provincial_labor_agency(X) :- labor_subleasing_enterprise(X).
% r0584 BLLD_45-2019.D56.K6 (compiled)
may_handle_labor_discipline_violation(X) :- labor_subleasing_enterprise(X), return_employee(X), violate_labor_discipline(X).
% r0585 BLLD_45-2019.D57.K1 (compiled)
must_notify_internal_labor_regulations(X) :- subleasing_hiring_party(X).
% r0586 BLLD_45-2019.D57.K1 (compiled)
must_notify_other_regulations(X) :- subleasing_hiring_party(X).
% r0587 BLLD_45-2019.D57.K1 (compiled)
must_instruct_on_internal_labor_regulations(X) :- subleasing_hiring_party(X).
% r0588 BLLD_45-2019.D57.K1 (compiled)
must_instruct_on_other_regulations(X) :- subleasing_hiring_party(X).
% r0589 BLLD_45-2019.D57.K2 (compiled)
forbidden_discriminate_subleased_working_conditions(X) :- subleasing_hiring_party(X).
% r0590 BLLD_45-2019.D57.K3 (compiled)
may_agree_on_night_work(X) :- subleasing_hiring_party(X).
% r0591 BLLD_45-2019.D57.K3 (compiled)
may_agree_on_overtime(X) :- subleasing_hiring_party(X).
% r0592 BLLD_45-2019.D57.K4 (compiled)
may_agree_with_subleased_worker_and_enterprise(X) :- subleasing_hiring_party(X), not terminate(X).
% r0593 BLLD_45-2019.D57.K4 (compiled)
may_officially_recruit_subleased_employee(X) :- subleasing_hiring_party(X), not terminate(X).
% r0594 BLLD_45-2019.D57.K5 (compiled)
may_return_subleased_employee(X) :- subleasing_hiring_party(X), -meet_agreed_requirements(X).
% r0595 BLLD_45-2019.D57.K5 (compiled)
may_return_subleased_employee(X) :- subleasing_hiring_party(X), violate_labor_discipline(X).
% r0596 BLLD_45-2019.D57.K6 (compiled)
must_provide_evidence_of_subleased_worker_violation(X) :- subleasing_hiring_party(X).
% r0597 BLLD_45-2019.D57.K6 (compiled)
consider_labor_discipline(X) :- labor_subleasing_enterprise(X).
% r0598 BLLD_45-2019.D58.K1 (compiled)
must_perform_work(X) :- subleased_employee(X), under_labor_contract_with_subleasing_enterprise(X).
% r0599 BLLD_45-2019.D58.K2 (compiled)
must_comply_with_labor_discipline(X) :- subleased_employee(X).
% r0600 BLLD_45-2019.D58.K2 (compiled)
must_comply_with_internal_labor_regulations(X) :- subleased_employee(X).
% r0601 BLLD_45-2019.D58.K2 (compiled)
must_under_subleasing_hiring_party_management(X) :- subleased_employee(X).
% r0602 BLLD_45-2019.D58.K3 (compiled)
may_receive_equal_pay_to_hiring_party_employee(X) :- subleased_employee(X).
% r0603 BLLD_45-2019.D58.K4 (compiled)
may_lodge_complaint(X) :- subleased_employee(X), violate_labor_sublease_contract(X).
% r0604 BLLD_45-2019.D59.K1 (compiled)
may_freely_choose_vocational_training(X) :- employee(X).
% r0605 BLLD_45-2019.D59.K1 (compiled)
may_freely_participate_in_national_skill_assessment(X) :- employee(X).
% r0606 BLLD_45-2019.D59.K1 (compiled)
may_freely_develop_occupational_competence(X) :- employee(X).
% r0607 BLLD_45-2019.D60.K1 (compiled)
must_develop_annual_plan(X) :- employer(X).
% r0608 BLLD_45-2019.D60.K1 (compiled)
must_allocate_funds_for_occupational_training(X) :- employer(X).
% r0609 BLLD_45-2019.D60.K1 (compiled)
must_provide_training(X) :- employer(X), transfer_to_another_occupation(X).
% r0610 BLLD_45-2019.D60.K2 (compiled)
must_report_training_results_to_provincial_agency(X) :- employer(X), annually(X).
% r0611 BLLD_45-2019.D61.K1 (compiled)
vocational_training_to_work_for_employer(X) :- recruit(X), provide_vocational_training(X), at_workplace(X).
% r0613 BLLD_45-2019.D61.K2 (compiled)
apprenticeship_to_work_for_employer(X) :- recruit(X), guide_work_practice(X), practice_occupation(X), according_to_job_position(X), at_workplace(X).
% r0614 BLLD_45-2019.D61.K2 (compiled)
up_to_3_months(X) :- apprenticeship_term(X).
% r0615 BLLD_45-2019.D61.K3 (compiled)
may_neg_register_vocational_education_activities(X) :- employer(X), work_for_employer(X), recruit_for_vocational_training(X).
% r0616 BLLD_45-2019.D61.K3 (compiled)
may_neg_register_vocational_education_activities(X) :- employer(X), work_for_employer(X), recruit_for_apprenticeship(X).
% r0617 BLLD_45-2019.D61.K3 (compiled)
forbidden_charge_tuition_fees(X) :- employer(X), work_for_employer(X), recruit_for_vocational_training(X).
% r0618 BLLD_45-2019.D61.K3 (compiled)
forbidden_charge_tuition_fees(X) :- employer(X), work_for_employer(X), recruit_for_apprenticeship(X).
% r0619 BLLD_45-2019.D61.K3 (compiled)
must_sign_training_contract_under_vocational_law(X) :- employer(X), work_for_employer(X), recruit_for_vocational_training(X).
% r0620 BLLD_45-2019.D61.K3 (compiled)
must_sign_training_contract_under_vocational_law(X) :- employer(X), work_for_employer(X), recruit_for_apprenticeship(X).
% r0621 BLLD_45-2019.D61.K4 (compiled)
must_aged_14_or_older(X) :- vocational_trainee_or_apprentice(X).
% r0622 BLLD_45-2019.D61.K4 (compiled)
must_have_adequate_health_for_training_requirements(X) :- vocational_trainee_or_apprentice(X).
% r0623 BLLD_45-2019.D61.K4 (compiled)
must_aged_18_or_older(X) :- vocational_trainee_or_apprentice(X), in_heavy_hazardous_dangerous_job_list(X), not art_physical_training_and_sports_field(X).
% r0624 BLLD_45-2019.D61.K5 (compiled)
receive_agreed_wage(X) :- vocational_trainee_or_apprentice(X), during_vocational_training_or_apprenticeship(X), directly_work(X).
% r0625 BLLD_45-2019.D61.K5 (compiled)
receive_agreed_wage(X) :- vocational_trainee_or_apprentice(X), during_vocational_training_or_apprenticeship(X), participate_in_labor(X).
% r0626 BLLD_45-2019.D61.K6 (compiled)
must_conclude_employment_contract(X) :- both_parties(X), meet_conditions_prescribed_by_this_code(X), vocational_training_term_expires(X).
% r0627 BLLD_45-2019.D61.K6 (compiled)
must_conclude_employment_contract(X) :- both_parties(X), meet_conditions_prescribed_by_this_code(X), apprenticeship_term_expires(X).
% r0628 BLLD_45-2019.D62.K1 (compiled)
must_conclude_vocational_training_contract(X) :- both_parties(X), domestically_or_abroad(X), from_employer_funds_including_partner_funding(X), trained_to_upgrade_occupational_skills(X).
% r0629 BLLD_45-2019.D62.K1 (compiled)
must_conclude_vocational_training_contract(X) :- both_parties(X), domestically_or_abroad(X), from_employer_funds_including_partner_funding(X), retrained(X).
% r0630 BLLD_45-2019.D62.K1 (compiled)
must_made_in_two_copies(X) :- vocational_training_contract(X).
% r0631 BLLD_45-2019.D62.K1 (compiled)
must_retain_one_copy(X) :- each_party(X).
% r0632 BLLD_45-2019.D62.K2.a (compiled)
must_training_occupation(X) :- vocational_training_contract(X).
% r0633 BLLD_45-2019.D62.K2.b (compiled)
must_training_location_duration_and_wages(X) :- vocational_training_contract(X).
% r0634 BLLD_45-2019.D62.K2.c (compiled)
must_committed_working_period_after_training(X) :- vocational_training_contract(X).
% r0635 BLLD_45-2019.D62.K2.d (compiled)
must_training_costs(X) :- vocational_training_contract(X).
% r0636 BLLD_45-2019.D62.K2.d (compiled)
must_training_cost_reimbursement_liability(X) :- vocational_training_contract(X).
% r0637 BLLD_45-2019.D62.K2.dd (compiled)
must_employer_responsibilities(X) :- vocational_training_contract(X).
% r0638 BLLD_45-2019.D62.K2.e (compiled)
must_employee_responsibilities(X) :- vocational_training_contract(X).
% r0639 BLLD_45-2019.D62.K3 (compiled)
include_valid_trainer_costs(X) :- training_costs(X).
% r0640 BLLD_45-2019.D62.K3 (compiled)
include_valid_learning_material_costs(X) :- training_costs(X).
% r0641 BLLD_45-2019.D62.K3 (compiled)
include_valid_school_and_class_costs(X) :- training_costs(X).
% r0642 BLLD_45-2019.D62.K3 (compiled)
include_valid_machinery_and_equipment_costs(X) :- training_costs(X).
% r0643 BLLD_45-2019.D62.K3 (compiled)
include_valid_practice_material_costs(X) :- training_costs(X).
% r0644 BLLD_45-2019.D62.K3 (compiled)
include_valid_other_learner_support_costs(X) :- training_costs(X).
% r0645 BLLD_45-2019.D62.K3 (compiled)
include_valid_learner_wage_and_insurance_costs(X) :- training_costs(X).
% r0646 BLLD_45-2019.D62.K3 (compiled)
include_travel_costs(X) :- training_costs(X), sent_for_training_abroad(X).
% r0647 BLLD_45-2019.D62.K3 (compiled)
include_living_costs_during_training(X) :- training_costs(X), sent_for_training_abroad(X).
% r0648 BLLD_45-2019.D63.K1 (compiled)
workplace_dialogue(X) :- share_info_consult_discuss_at_workplace(X).
% r0649 BLLD_45-2019.D63.K1 (compiled)
enhance_understanding_and_cooperation(X) :- share_info_consult_discuss_at_workplace(X).
% r0650 BLLD_45-2019.D63.K1 (compiled)
strive_for_mutually_beneficial_solutions(X) :- share_info_consult_discuss_at_workplace(X).
% r0651 BLLD_45-2019.D63.K2.a (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), periodically_at_least_once_a_year(X).
% r0652 BLLD_45-2019.D63.K2.b (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), request_by_one_or_all_parties(X).
% r0653 BLLD_45-2019.D63.K2.c (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), case_arises(X), applies_d36_k1_a(X).
% r0654 BLLD_45-2019.D63.K2.c (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), case_arises(X), applies_d42(X).
% r0655 BLLD_45-2019.D63.K2.c (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), case_arises(X), applies_d44(X).
% r0656 BLLD_45-2019.D63.K2.c (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), case_arises(X), applies_d93(X).
% r0657 BLLD_45-2019.D63.K2.c (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), case_arises(X), applies_d104(X).
% r0658 BLLD_45-2019.D63.K2.c (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), case_arises(X), applies_d118(X).
% r0659 BLLD_45-2019.D63.K2.c (compiled_child_or)
must_organize_workplace_dialogue(X) :- employer(X), case_arises(X), applies_d128_k1(X).
% r0660 BLLD_45-2019.D64.K1 (compiled)
mandatory_dialogue_contents(X) :- applies_d63_k2_c(X).
% r0661 BLLD_45-2019.D64.K2 (compiled)
conduct_dialogue(X) :- parties(X).
% r0662 BLLD_45-2019.D64.K2.a (compiled)
production_and_business_situation_of_employer(X) :- parties(X).
% r0663 BLLD_45-2019.D64.K2.b (compiled)
implement_employment_contract(X) :- parties(X).
% r0664 BLLD_45-2019.D64.K2.b (compiled)
implement_collective_labor_agreement(X) :- parties(X).
% r0665 BLLD_45-2019.D64.K2.b (compiled)
implement_internal_labor_regulations(X) :- parties(X).
% r0666 BLLD_45-2019.D64.K2.b (compiled)
implement_regulations(X) :- parties(X).
% r0667 BLLD_45-2019.D64.K2.b (compiled)
implement_other_workplace_commitments_agreements(X) :- parties(X).
% r0668 BLLD_45-2019.D64.K2.c (compiled)
working_conditions(X) :- parties(X).
% r0669 BLLD_45-2019.D64.K2.d (compiled)
may_requests_of_employees_and_reps_to_employer(X) :- parties(X).
% r0670 BLLD_45-2019.D64.K2.dd (compiled)
requests_of_employer_to_employees_and_reps(X) :- parties(X).
% r0671 BLLD_45-2019.D64.K2.e (compiled)
other_contents_of_interest_to_parties(X) :- parties(X).
% r0672 BLLD_45-2019.D65 (compiled)
collective_bargaining(X) :- negotiate_between_employee_rep_and_employer(X).
% r0673 BLLD_45-2019.D65 (compiled)
establish_working_conditions(X) :- negotiate_between_employee_rep_and_employer(X).
% r0674 BLLD_45-2019.D65 (compiled)
regulate_relationship_between_parties(X) :- negotiate_between_employee_rep_and_employer(X).
% r0675 BLLD_45-2019.D65 (compiled)
build_progressive_harmonious_labor_relations(X) :- negotiate_between_employee_rep_and_employer(X).
% r0676 BLLD_45-2019.D66 (compiled)
conducted(X) :- collective_bargaining(X), under_principles(X).
% r0677 BLLD_45-2019.D67 (compiled)
select_one_or_more_contents(X) :- bargaining_parties(X).
% r0678 BLLD_45-2019.D67 (compiled)
collective_bargaining(X) :- bargaining_parties(X).
% r0679 BLLD_45-2019.D67.K1 (compiled)
wages_allowances_bonuses_and_other_benefits(X) :- bargaining_parties(X).
% r0680 BLLD_45-2019.D67.K2 (compiled)
labor_norms_working_hours_and_rest_periods(X) :- bargaining_parties(X).
% r0681 BLLD_45-2019.D67.K3 (compiled)
ensure_employment(X) :- bargaining_parties(X).
% r0682 BLLD_45-2019.D67.K4 (compiled)
ensure_occupational_safety_and_health(X) :- bargaining_parties(X).
% r0683 BLLD_45-2019.D67.K4 (compiled)
implement_internal_labor_regulations(X) :- bargaining_parties(X).
% r0684 BLLD_45-2019.D67.K5 (compiled)
operating_conditions_and_relations_of_rep_org(X) :- bargaining_parties(X).
% r0685 BLLD_45-2019.D67.K6 (compiled)
mechanisms_to_prevent_and_settle_labor_disputes(X) :- bargaining_parties(X).
% r0686 BLLD_45-2019.D67.K7 (compiled)
ensure_gender_equality(X) :- bargaining_parties(X).
% r0687 BLLD_45-2019.D67.K7 (compiled)
maternity_protection(X) :- bargaining_parties(X).
% r0688 BLLD_45-2019.D67.K7 (compiled)
take_paid_annual_leave(X) :- bargaining_parties(X).
% r0689 BLLD_45-2019.D67.K7 (compiled)
prevent_workplace_violence_and_sexual_harassment(X) :- bargaining_parties(X).
% r0690 BLLD_45-2019.D67.K7 (compiled)
combat_workplace_violence_and_sexual_harassment(X) :- bargaining_parties(X).
% r0691 BLLD_45-2019.D67.K8 (compiled)
other_contents_of_interest_to_parties(X) :- bargaining_parties(X).
% r0692 BLLD_45-2019.D68.K1 (compiled)
may_request_collective_bargaining(X) :- grassroots_employee_representative_organization(X), reach_minimum_membership_rate_in_enterprise(X).
% r0693 BLLD_45-2019.D68.K2 (compiled)
be_organization_with_most_members_in_enterprise(X) :- organization_entitled_to_request_bargaining(X), have_multiple_qualifying_grassroots_rep_orgs(X), applies_d68_k1(X).
% r0694 BLLD_45-2019.D68.K2 (compiled)
may_participate_in_collective_bargaining(X) :- other_grassroots_employee_representative_orgs(X), agreed_by_org_entitled_to_request_bargaining(X).
% r0695 BLLD_45-2019.D68.K3 (compiled)
may_voluntarily_combine_with_each_other(X) :- grassroots_employee_representative_organization(X), have_multiple_grassroots_employee_rep_orgs(X), -any_organization_meets_regulations(X), applies_d68_k1(X).
% r0696 BLLD_45-2019.D68.K3 (compiled)
may_request_collective_bargaining(X) :- grassroots_employee_representative_organization(X), have_multiple_grassroots_employee_rep_orgs(X), -any_organization_meets_regulations(X), applies_d68_k1(X).
% r0697 BLLD_45-2019.D68.K3 (compiled)
must_reach_minimum_rate(X) :- total_members_of_these_organizations(X), have_multiple_grassroots_employee_rep_orgs(X), -any_organization_meets_regulations(X), applies_d68_k1(X).
% r0698 BLLD_45-2019.D69.K1 (compiled)
agree_on_number_of_bargaining_participants(X) :- parties(X).
% r0699 BLLD_45-2019.D69.K2 (compiled)
decide_bargaining_participants_composition(X) :- that_party(X).
% r0700 BLLD_45-2019.D69.K2 (compiled)
decide_number_of_reps_of_each_org_in_bargaining(X) :- organization_entitled_to_request_bargaining(X), have_multiple_rep_orgs_in_collective_bargaining(X), applies_d68_k2(X).
% r0701 BLLD_45-2019.D69.K2 (compiled)
agree_on_number_of_reps_of_each_organization(X) :- those_organizations(X), have_multiple_rep_orgs_in_collective_bargaining(X).
% r0702 BLLD_45-2019.D69.K2 (compiled)
determine_reps_proportionally_by_membership(X) :- each_organization(X), have_multiple_rep_orgs_in_collective_bargaining(X), -reach_agreement(X), applies_d68_k3(X).
% r0703 BLLD_45-2019.D69.K3 (compiled)
may_invite_higher_level_rep_org_as_bargaining_rep(X) :- each_collective_bargaining_party(X).
% r0704 BLLD_45-2019.D69.K3 (compiled)
forbidden_refuse(X) :- other_party(X).
% r0705 BLLD_45-2019.D69.K3 (compiled)
forbidden_exceed_number(X) :- collective_bargaining_reps_of_each_party(X), not agreed_by_other_party(X).
% r0706 BLLD_45-2019.D71.K1.a (compiled_child_or)
collective_bargaining_fails(X) :- collective_bargaining(X), refuse_to_bargain(X).
% r0707 BLLD_45-2019.D71.K1.a (compiled_child_or)
collective_bargaining_fails(X) :- collective_bargaining(X), -conduct_bargaining_within_time_limit(X).
% r0708 BLLD_45-2019.D71.K1.b (compiled_child_or)
collective_bargaining_fails(X) :- collective_bargaining(X), time_limit_expires(X), -reach_agreement(X).
% r0709 BLLD_45-2019.D71.K1.c (compiled_child_or)
collective_bargaining_fails(X) :- collective_bargaining(X), -time_limit_expires(X), jointly_determine_bargaining_fails_to_agree(X), jointly_declare_bargaining_fails_to_agree(X).
% r0710 BLLD_45-2019.D71.K2 (compiled)
conduct_labor_dispute_settlement_procedures(X) :- bargaining_parties(X), collective_bargaining_fails(X).
% r0711 BLLD_45-2019.D71.K2 (compiled)
forbidden_organize_strike(X) :- employee_representative_organization(X), during_labor_dispute_settlement(X).
% r0712 BLLD_45-2019.D72.K2 (compiled)
agree_on_sectoral_or_multi_enterprise_process(X) :- parties(X), applies_d73(X).
% r0713 BLLD_45-2019.D72.K2 (compiled)
include_agreeing_to_bargain_through_council(X) :- applies_d73(X).
% r0714 BLLD_45-2019.D72.K3 (compiled)
decide_bargaining_representatives(X) :- sectoral_trade_union_and_employers_rep_org(X), sectoral_collective_bargaining(X).
% r0715 BLLD_45-2019.D72.K3 (compiled)
decide_bargaining_representatives(X) :- bargaining_parties(X), multi_enterprise_collective_bargaining(X), based_on_voluntariness_and_agreement(X).
% r0716 BLLD_45-2019.D73.K1 (compiled)
may_request_peoples_committee_to_establish_council(X) :- multi_enterprise_collective_bargaining_parties(X), based_on_consensus(X).
% r0717 BLLD_45-2019.D73.K1 (compiled)
may_collective_bargaining(X) :- multi_enterprise_collective_bargaining_parties(X), based_on_consensus(X).
% r0718 BLLD_45-2019.D73.K2 (compiled)
decide_to_establish_collective_bargaining_council(X) :- provincial_peoples_committee(X), receive_request_from_multi_enterprise_parties(X).
% r0719 BLLD_45-2019.D73.K2 (compiled)
organize_collective_bargaining(X) :- provincial_peoples_committee(X), receive_request_from_multi_enterprise_parties(X).
% r0720 BLLD_45-2019.D73.K2.a (compiled)
decide_council_chairperson(X) :- parties(X).
% r0721 BLLD_45-2019.D73.K2.a (compiled)
must_coordinate_bargaining_council_activities(X) :- council_chairperson(X).
% r0722 BLLD_45-2019.D73.K2.a (compiled)
must_support_parties_collective_bargaining(X) :- council_chairperson(X).
% r0723 BLLD_45-2019.D73.K2.b (compiled)
appointed_by_each_collective_bargaining_party(X) :- each_party(X).
% r0724 BLLD_45-2019.D73.K2.b (compiled)
agree_on_number_of_council_reps_of_each_party(X) :- parties(X).
% r0725 BLLD_45-2019.D73.K2.c (compiled)
rep_of_provincial_peoples_committee(X) :- collective_bargaining_council(X).
% r0726 BLLD_45-2019.D73.K3 (compiled)
conduct_bargaining(X) :- collective_bargaining_council(X), at_request_of_parties(X).
% r0727 BLLD_45-2019.D73.K3 (compiled)
self_terminate_operations(X) :- collective_bargaining_council(X), concluded(X).
% r0728 BLLD_45-2019.D73.K3 (compiled)
self_terminate_operations(X) :- collective_bargaining_council(X), as_agreed_by_parties(X).
% r0729 BLLD_45-2019.D73.K4 (compiled)
prescribe_functions(X) :- minister_of_labor_invalids_and_social_affairs(X).
% r0730 BLLD_45-2019.D73.K4 (compiled)
prescribe_tasks(X) :- minister_of_labor_invalids_and_social_affairs(X).
% r0731 BLLD_45-2019.D73.K4 (compiled)
prescribe_bargaining_council_activities(X) :- minister_of_labor_invalids_and_social_affairs(X).
% r0732 BLLD_45-2019.D75.K1 (compiled)
collective_bargaining_agreement(X) :- agreement_reached_through_collective_bargaining(X), concluded_in_writing(X).
% r0733 BLLD_45-2019.D75.K1 (compiled)
include_enterprise_collective_agreement(X) :- collective_bargaining_agreement(X).
% r0734 BLLD_45-2019.D75.K1 (compiled)
include_sectoral_collective_agreement(X) :- collective_bargaining_agreement(X).
% r0735 BLLD_45-2019.D75.K1 (compiled)
include_multi_enterprise_collective_agreement(X) :- collective_bargaining_agreement(X).
% r0736 BLLD_45-2019.D75.K1 (compiled)
include_other_collective_agreements(X) :- collective_bargaining_agreement(X).
% r0737 BLLD_45-2019.D75.K2 (compiled)
forbidden_contrary_to_law(X) :- collective_bargaining_agreement_content(X).
% r0738 BLLD_45-2019.D75.K2 (compiled)
encourage_more_favorable_than_law(X) :- collective_bargaining_agreement_content(X).
% r0739 BLLD_45-2019.D76.K1 (compiled)
must_consult_all_employees_in_enterprise(X) :- draft_collective_bargaining_agreement(X), enterprise_collective_bargaining_agreement(X), concluded(X), negotiated_by_parties(X).
% r0740 BLLD_45-2019.D76.K1 (compiled)
may_concluded(X) :- enterprise_collective_bargaining_agreement(X), over_50_percent_enterprise_employees_vote_in_favor(X).
% r0741 BLLD_45-2019.D76.K2 (compiled)
consulted_persons_include_all_rep_org_leaders(X) :- sectoral_collective_bargaining_agreement(X).
% r0742 BLLD_45-2019.D76.K2 (compiled)
may_concluded(X) :- sectoral_collective_bargaining_agreement(X), over_50_percent_total_consulted_vote_in_favor(X).
% r0743 BLLD_45-2019.D76.K2 (compiled)
consulted_persons_include(X) :- multi_enterprise_collective_bargaining_agreement(X).
% r0744 BLLD_45-2019.D76.K2 (compiled)
sign_multi_enterprise_collective_agreement(X) :- enterprise(X), over_50_percent_consulted_persons_vote_in_favor(X).
% r0745 BLLD_45-2019.D76.K3 (compiled)
decide_draft_cba_voting_time_place_method(X) :- employee_representative_organization(X).
% r0746 BLLD_45-2019.D76.K3 (compiled)
forbidden_affect_normal_business_of_negotiating_enterprise(X) :- employee_representative_organization(X).
% r0747 BLLD_45-2019.D76.K3 (compiled)
forbidden_cause_difficulties(X) :- employer(X).
% r0748 BLLD_45-2019.D76.K3 (compiled)
forbidden_obstruct(X) :- employer(X).
% r0749 BLLD_45-2019.D76.K3 (compiled)
forbidden_interfere_with_draft_cba_voting_process(X) :- employer(X).
% r0750 BLLD_45-2019.D76.K4 (compiled)
signed_by_lawful_representatives_of_parties(X) :- collective_bargaining_agreement(X).
% r0751 BLLD_45-2019.D76.K4 (compiled)
signed_by_council_chair_and_parties_reps(X) :- multi_enterprise_collective_bargaining_agreement(X), conducted_through_collective_bargaining_council(X).
% r0752 BLLD_45-2019.D76.K5 (compiled)
must_sent_to_signatories_and_provincial_labor_agency(X) :- collective_bargaining_agreement(X).
% r0753 BLLD_45-2019.D76.K5 (compiled)
must_receive_one_copy(X) :- each_employer_and_employee_rep_org_in_agreement(X), sectoral_collective_bargaining_agreement(X).
% r0754 BLLD_45-2019.D76.K5 (compiled)
must_receive_one_copy(X) :- each_employer_and_employee_rep_org_in_agreement(X), multi_enterprise_collective_bargaining_agreement(X).
% r0755 BLLD_45-2019.D76.K6 (compiled)
must_announce_to_employees(X) :- employer(X), collective_bargaining_agreement_concluded(X).
% r0756 BLLD_45-2019.D77 (compiled)
must_send_collective_agreement_to_provincial_agency(X) :- employer_participating_in_collective_agreement(X), within_10_days_of_signing_collective_agreement(X).
% r0757 BLLD_45-2019.D78.K1 (compiled)
agree_on_collective_agreement_effective_date(X) :- parties(X).
% r0758 BLLD_45-2019.D78.K1 (compiled)
recorded_in_collective_agreement(X) :- collective_bargaining_agreement_effective_date(X).
% r0759 BLLD_45-2019.D78.K1 (compiled)
effective_from_date_of_conclusion(X) :- collective_bargaining_agreement(X), not agree_on_collective_agreement_effective_date(X).
% r0760 BLLD_45-2019.D78.K1 (compiled)
must_respect_and_implement_collective_agreement(X) :- parties(X), be_effective(X).
% r0761 BLLD_45-2019.D78.K2 (compiled)
apply_to_employer_and_all_enterprise_employees(X) :- enterprise_collective_bargaining_agreement(X).
% r0762 BLLD_45-2019.D78.K2 (compiled)
apply_to_participating_employers_and_employees(X) :- sectoral_and_multi_enterprise_cba(X).
% r0763 BLLD_45-2019.D78.K3 (compiled)
have_term_from_1_to_3_years(X) :- collective_bargaining_agreement(X).
% r0764 BLLD_45-2019.D78.K3 (compiled)
agree_on_specific_term(X) :- parties(X).
% r0765 BLLD_45-2019.D78.K3 (compiled)
record_specific_term_in_collective_agreement(X) :- parties(X).
% r0766 BLLD_45-2019.D78.K3 (compiled)
may_agree_on_different_terms_for_cba_contents(X) :- parties(X).
% r0767 BLLD_45-2019.D79.K1 (compiled)
must_fully_implement_effective_collective_agreement(X) :- employer_and_employee_including_subsequent_hires(X).
% r0768 BLLD_45-2019.D79.K2 (compiled)
must_implement_according_to_collective_agreement(X) :- prior_contract_lower_than_collective_agreement(X).
% r0769 BLLD_45-2019.D79.K2 (compiled)
must_amend_to_conform(X) :- employer_regulations(X), -conform_to_collective_bargaining_agreement(X).
% r0770 BLLD_45-2019.D79.K2 (compiled)
implement_according_to_corresponding_cba_terms(X) :- during_period_pending_amendment(X).
% r0771 BLLD_45-2019.D79.K3 (compiled)
may_request_compliance_with_collective_agreement(X) :- one_party(X), claim_other_party_breaches_collective_agreement(X).
% r0772 BLLD_45-2019.D79.K3 (compiled)
must_jointly_consider_and_resolve(X) :- parties(X), claim_other_party_breaches_collective_agreement(X).
% r0773 BLLD_45-2019.D79.K3 (compiled)
may_request_collective_labor_dispute_settlement(X) :- each_party(X), claim_other_party_breaches_collective_agreement(X), -successfully_resolved(X), under_provisions_of_law(X).
% r0774 BLLD_45-2019.D80.K1 (compiled)
may_bargain_to_consider_continuing_old_enterprise_cba(X) :- succeeding_employer_and_employee_rep_org(X), enterprise_restructuring_or_asset_transfer(X), based_on_labor_utilization_plan(X).
% r0775 BLLD_45-2019.D80.K1 (compiled)
may_amend_old_enterprise_collective_agreement(X) :- succeeding_employer_and_employee_rep_org(X), enterprise_restructuring_or_asset_transfer(X), based_on_labor_utilization_plan(X).
% r0776 BLLD_45-2019.D80.K1 (compiled)
may_supplement_old_enterprise_collective_agreement(X) :- succeeding_employer_and_employee_rep_org(X), enterprise_restructuring_or_asset_transfer(X), based_on_labor_utilization_plan(X).
% r0777 BLLD_45-2019.D80.K1 (compiled)
may_conduct_bargaining(X) :- succeeding_employer_and_employee_rep_org(X), enterprise_restructuring_or_asset_transfer(X), based_on_labor_utilization_plan(X).
% r0778 BLLD_45-2019.D80.K1 (compiled)
may_enter_into_new_collective_bargaining_agreement(X) :- succeeding_employer_and_employee_rep_org(X), enterprise_restructuring_or_asset_transfer(X), based_on_labor_utilization_plan(X).
% r0779 BLLD_45-2019.D80.K2 (compiled)
settle_rights_and_interests(X) :- employee(X), enterprise_collective_agreement_expires(X), cease_operations(X), under_provisions_of_law(X).
% r0780 BLLD_45-2019.D81.K1 (compiled)
implemented(X) :- cbas_provide_differently_on_employee_rights(X), under_contents_most_favorable_to_employee(X).
% r0781 BLLD_45-2019.D81.K2 (compiled)
may_develop_enterprise_cba_with_more_favorable_terms(X) :- enterprise(X), subject_to_sectoral_or_multi_enterprise_cba(X), -have_enterprise_collective_bargaining_agreement(X).
% r0782 BLLD_45-2019.D82.K1 (compiled)
may_amend(X) :- collective_bargaining_agreement(X), under_voluntary_agreement_of_parties(X), through_collective_bargaining(X).
% r0783 BLLD_45-2019.D82.K1 (compiled)
may_supplement(X) :- collective_bargaining_agreement(X), under_voluntary_agreement_of_parties(X), through_collective_bargaining(X).
% r0784 BLLD_45-2019.D82.K1 (compiled)
implemented_as_cba_negotiation_and_signing(X) :- amend_supplement_collective_agreement(X).
% r0785 BLLD_45-2019.D82.K2 (compiled)
must_amend_cba_to_conform_with_law(X) :- parties(X), law_change_renders_cba_incompatible(X).
% r0786 BLLD_45-2019.D82.K2 (compiled)
must_supplement_cba_to_conform_with_law(X) :- parties(X), law_change_renders_cba_incompatible(X).
% r0787 BLLD_45-2019.D82.K2 (compiled)
implement_rights_and_interests(X) :- employee(X), under_provisions_of_law(X), during_cba_amendment_period(X).
% r0788 BLLD_45-2019.D82.K2 (compiled)
implement_rights_and_interests(X) :- employee(X), under_provisions_of_law(X), during_cba_supplementation_period(X).
% r0789 BLLD_45-2019.D83 (compiled)
may_conduct_bargaining(X) :- parties(X), within_90_days_before_collective_agreement_expiry(X).
% r0790 BLLD_45-2019.D83 (compiled)
may_extend_collective_agreement_term(X) :- parties(X), within_90_days_before_collective_agreement_expiry(X).
% r0791 BLLD_45-2019.D83 (compiled)
may_enter_into_new_collective_bargaining_agreement(X) :- parties(X), within_90_days_before_collective_agreement_expiry(X).
% r0792 BLLD_45-2019.D83 (compiled)
must_collect_opinions(X) :- parties(X), agree_to_extend_collective_agreement_term(X).
% r0793 BLLD_45-2019.D83 (compiled)
continued_for_up_to_90_days_from_expiry(X) :- old_collective_bargaining_agreement(X), collective_bargaining_agreement_expires(X), continue_to_bargain(X), not have_other_agreement(X).
% r0794 BLLD_45-2019.D84.K1 (compiled)
request_competent_agency_to_expand_cba_scope(X) :- employer_or_employee_representative_org(X), covers_over_75_percent_employees_or_enterprises(X).
% r0795 BLLD_45-2019.D84.K2 (compiled)
prescribe_details(X) :- government(X), applies_d84_k1(X).
% r0796 BLLD_45-2019.D84.K2 (compiled)
prescribe_cba_expansion_procedures_and_authority(X) :- government(X), applies_d84_k1(X).
% r0797 BLLD_45-2019.D85.K1 (compiled)
may_join_sectoral_collective_agreement(X) :- enterprise(X), consensus_of_all_member_employers_and_rep_orgs(X), not blocked(r0797, X).
% r0798 BLLD_45-2019.D85.K1 (compiled)
may_join_multi_enterprise_collective_agreement(X) :- enterprise(X), consensus_of_all_member_employers_and_rep_orgs(X), not blocked(r0798, X).
% r0799 BLLD_45-2019.D85.K2 (compiled)
may_withdraw_from_collective_bargaining_agreement(X) :- sectoral_or_multi_enterprise_cba_member(X), consensus_of_all_member_employers_and_rep_orgs(X), not have_special_difficulties_in_production_business(X).
% r0800 BLLD_45-2019.D86.K1 (compiled)
partially_invalid(X) :- collective_bargaining_agreement(X), violate_law(X).
% r0801 BLLD_45-2019.D86.K2.a (compiled_child_or)
wholly_invalid(X) :- collective_bargaining_agreement(X), violate_law(X).
% r0802 BLLD_45-2019.D86.K2.b (compiled_child_or)
wholly_invalid(X) :- collective_bargaining_agreement(X), -within_authority(X).
% r0803 BLLD_45-2019.D86.K2.c (compiled_child_or)
wholly_invalid(X) :- collective_bargaining_agreement(X), -comply_with_cba_negotiation_and_signing_process(X).
% r0804 BLLD_45-2019.D88 (compiled)
settle_invalid_cba_rights_obligations_interests(X) :- parties(X), collective_bargaining_agreement_declared_invalid(X), under_law_and_lawful_employment_contract_terms(X).
% r0805 BLLD_45-2019.D89 (compiled)
pay_all_collective_agreement_costs(X) :- employer_side(X).
% r0806 BLLD_45-2019.D90.K1 (compiled)
wage(X) :- amount_of_money(X), pay_to_perform_work(X), under_agreement(X).
% r0807 BLLD_45-2019.D90.K1 (compiled)
include_wage_based_on_job_or_title(X) :- wage(X).
% r0808 BLLD_45-2019.D90.K1 (compiled)
include_wage_allowances(X) :- wage(X).
% r0809 BLLD_45-2019.D90.K1 (compiled)
include_other_additional_payments(X) :- wage(X).
% r0810 BLLD_45-2019.D90.K2 (compiled)
forbidden_lower_than_minimum_wage(X) :- wage_based_on_job_or_title(X).
% r0811 BLLD_45-2019.D90.K3 (compiled)
must_ensure_equal_pay(X) :- employer(X).
% r0812 BLLD_45-2019.D90.K3 (compiled)
must_neg_discriminate_by_gender_for_work_of_equal_value(X) :- employer(X).
% r0813 BLLD_45-2019.D91.K1 (compiled)
minimum_wage(X) :- lowest_wage_for_simplest_work(X), under_normal_working_conditions(X).
% r0814 BLLD_45-2019.D91.K1 (compiled)
ensure_minimum_living_standard(X) :- minimum_wage(X), lowest_wage_for_simplest_work(X), under_normal_working_conditions(X).
% r0815 BLLD_45-2019.D91.K1 (compiled)
conform_to_socio_economic_development_conditions(X) :- minimum_wage(X), lowest_wage_for_simplest_work(X), under_normal_working_conditions(X).
% r0816 BLLD_45-2019.D91.K2 (compiled)
established_by_region(X) :- minimum_wage(X).
% r0817 BLLD_45-2019.D91.K2 (compiled)
fixed_by_month(X) :- minimum_wage(X).
% r0818 BLLD_45-2019.D91.K2 (compiled)
fixed_by_hour(X) :- minimum_wage(X).
% r0819 BLLD_45-2019.D91.K3 (compiled)
adjusted(X) :- minimum_wage(X), based_on(X).
% r0820 BLLD_45-2019.D91.K4 (compiled)
prescribe_details(X) :- government(X).
% r0821 BLLD_45-2019.D91.K4 (compiled)
decide_minimum_wage(X) :- government(X), based_on_national_wage_council_recommendation(X).
% r0822 BLLD_45-2019.D91.K4 (compiled)
announce_minimum_wage(X) :- government(X), based_on_national_wage_council_recommendation(X).
% r0823 BLLD_45-2019.D92.K1 (compiled)
national_wage_council(X) :- advisory_body_to_government(X).
% r0824 BLLD_45-2019.D92.K2 (compiled)
establish_wage_council_with_molisa_reps(X) :- prime_minister(X).
% r0825 BLLD_45-2019.D92.K2 (compiled)
establish_wage_council_with_vgcl(X) :- prime_minister(X).
% r0826 BLLD_45-2019.D92.K2 (compiled)
establish_wage_council_with_central_employer_reps(X) :- prime_minister(X).
% r0827 BLLD_45-2019.D92.K2 (compiled)
establish_wage_council_with_independent_experts(X) :- prime_minister(X).
% r0828 BLLD_45-2019.D92.K3 (compiled)
prescribe_national_wage_council_functions(X) :- government(X).
% r0829 BLLD_45-2019.D92.K3 (compiled)
prescribe_national_wage_council_tasks(X) :- government(X).
% r0830 BLLD_45-2019.D92.K3 (compiled)
prescribe_national_wage_council_structure(X) :- government(X).
% r0831 BLLD_45-2019.D92.K3 (compiled)
prescribe_national_wage_council_activities(X) :- government(X).
% r0832 BLLD_45-2019.D93.K1 (compiled)
must_develop_wage_scales_tables_and_labor_norms(X) :- employer(X).
% r0833 BLLD_45-2019.D93.K1 (compiled)
recruit(X) :- employer(X).
% r0834 BLLD_45-2019.D93.K1 (compiled)
employ_workers(X) :- employer(X).
% r0835 BLLD_45-2019.D93.K1 (compiled)
agree_wage_based_on_job_or_title_in_contract(X) :- employer(X).
% r0836 BLLD_45-2019.D93.K1 (compiled)
pay_wage(X) :- employer(X).
% r0837 BLLD_45-2019.D93.K2 (compiled)
must_average_level_achievable_by_majority_of_workers(X) :- labor_norm(X).
% r0838 BLLD_45-2019.D93.K2 (compiled)
must_applied_on_trial_basis(X) :- labor_norm(X), officially_issued(X).
% r0839 BLLD_45-2019.D93.K3 (compiled)
must_consult_grassroots_employee_representative_org(X) :- employer(X), has_grassroots_employee_representative_org(X), develop_wage_scales_tables_and_labor_norms(X).
% r0840 BLLD_45-2019.D93.K3 (compiled)
must_publicly_announced(X) :- wage_scales_tables_and_labor_norms(X), at_workplace(X), implemented(X).
% r0841 BLLD_45-2019.D94.K1 (compiled)
must_pay_wage_directly_fully_on_time(X) :- employer(X).
% r0842 BLLD_45-2019.D94.K1 (compiled)
may_pay_wage_to_authorized_person(X) :- employer(X), -receive_wage_directly(X).
% r0843 BLLD_45-2019.D94.K2 (compiled)
forbidden_restrict_wage_spending_autonomy(X) :- employer(X).
% r0844 BLLD_45-2019.D94.K2 (compiled)
forbidden_interfere_with_wage_spending_autonomy(X) :- employer(X).
% r0845 BLLD_45-2019.D94.K2 (compiled)
forbidden_force_wage_spending_on_designated_goods_services(X) :- employer(X).
% r0846 BLLD_45-2019.D95.K1 (compiled)
pay_wage(X) :- employer(X), base_on(X).
% r0847 BLLD_45-2019.D95.K2 (compiled)
in_vietnamese_dong(X) :- contractual_and_paid_wage(X).
% r0848 BLLD_45-2019.D95.K2 (compiled)
may_in_foreign_currency(X) :- contractual_and_paid_wage(X), foreign_worker_in_vietnam(X).
% r0849 BLLD_45-2019.D95.K3 (compiled)
must_notify_wage_statement(X) :- employer(X), at_each_wage_payment(X).
% r0850 BLLD_45-2019.D95.K3 (compiled)
must_specify_wage(X) :- employer(X), at_each_wage_payment(X).
% r0851 BLLD_45-2019.D95.K3 (compiled)
must_specify_overtime_wage(X) :- employer(X), at_each_wage_payment(X).
% r0852 BLLD_45-2019.D95.K3 (compiled)
must_specify_night_work_wage(X) :- employer(X), at_each_wage_payment(X).
% r0853 BLLD_45-2019.D95.K3 (compiled)
must_specify_deduction_content_and_amount(X) :- employer(X), at_each_wage_payment(X).
% r0854 BLLD_45-2019.D96.K1 (compiled)
agree_on_wage_payment_form(X) :- employer_and_employee(X).
% r0855 BLLD_45-2019.D96.K2 (compiled)
paid_in_cash(X) :- wage(X).
% r0856 BLLD_45-2019.D96.K2 (compiled)
paid_via_employee_personal_bank_account(X) :- wage(X).
% r0857 BLLD_45-2019.D96.K2 (compiled)
must_pay_account_opening_and_wage_transfer_fees(X) :- employer(X), paid_via_employee_personal_bank_account(X).
% r0858 BLLD_45-2019.D97.K1 (compiled)
may_receive_wage_after_working_hour_day_week(X) :- employee(X), receive_hourly_daily_weekly_wage(X).
% r0859 BLLD_45-2019.D97.K1 (compiled)
may_receive_lump_sum_wage(X) :- employee(X), receive_hourly_daily_weekly_wage(X), agree(X).
% r0860 BLLD_45-2019.D97.K1 (compiled)
must_receive_lump_sum_within_15_days(X) :- employee(X), receive_hourly_daily_weekly_wage(X), agree(X).
% r0861 BLLD_45-2019.D97.K2 (compiled)
may_receive_wage(X) :- employee(X), receive_monthly_wage(X).
% r0862 BLLD_45-2019.D97.K2 (compiled)
agreed_by_both_parties(X) :- wage_payment_time(X).
% r0863 BLLD_45-2019.D97.K2 (compiled)
must_fixed_at_periodic_time(X) :- wage_payment_time(X).
% r0864 BLLD_45-2019.D97.K3 (compiled)
may_receive_wage(X) :- piece_rate_or_task_based_employee(X), under_agreement(X).
% r0865 BLLD_45-2019.D97.K3 (compiled)
may_receive_monthly_wage_advance(X) :- piece_rate_or_task_based_employee(X), performed_over_multiple_months(X), according_to_work_volume_done_in_month(X).
% r0866 BLLD_45-2019.D97.K4 (compiled)
forbidden_delay_over_30_days(X) :- employer(X), due_to_force_majeure(X), take_all_remedial_measures(X), -pay_wage_on_time(X).
% r0867 BLLD_45-2019.D97.K4 (compiled)
must_compensate_interest_on_late_wage_payment(X) :- employer(X), due_to_force_majeure(X), take_all_remedial_measures(X), -pay_wage_on_time(X), pay_wage_late_by_at_least_15_days(X).
% r0868 BLLD_45-2019.D98.K1.a (compiled)
may_at_least_150_percent(X) :- employee(X), on_normal_days(X), work_overtime(X).
% r0869 BLLD_45-2019.D98.K1.b (compiled)
may_at_least_200_percent(X) :- employee(X), on_weekly_rest_days(X), work_overtime(X).
% r0870 BLLD_45-2019.D98.K1.c (compiled)
may_at_least_300_percent_excluding_holiday_wage(X) :- employee(X), on_holidays_tet_and_paid_leave_days(X), work_overtime(X).
% r0871 BLLD_45-2019.D98.K2 (compiled)
may_receive_additional_at_least_30_percent_wage(X) :- employee(X), work_at_night(X).
% r0872 BLLD_45-2019.D98.K3 (compiled)
may_receive_additional_20_percent_wage(X) :- employee(X), work_overtime_at_night(X).
% r0873 BLLD_45-2019.D99.K1 (compiled)
may_receive_full_wage(X) :- employee(X), at_fault(X), under_employment_contract(X), stop_working(X).
% r0874 BLLD_45-2019.D99.K2 (compiled)
-receive_wage(X) :- that_person(X), be_at_fault(X), stop_working(X).
% r0875 BLLD_45-2019.D99.K2 (compiled)
may_receive_agreed_wage_at_least_minimum_wage(X) :- other_employees_in_same_unit(X), be_at_fault(X), stop_working(X), stop_working(X).
% r0876 BLLD_45-2019.D99.K3 (compiled)
agree_on_work_stoppage_wage(X) :- both_parties(X), stop_working(X), power_water_incident_without_employer_fault(X).
% r0877 BLLD_45-2019.D99.K3 (compiled)
agree_on_work_stoppage_wage(X) :- both_parties(X), stop_working(X), disaster_fire_epidemic_hostility_or_relocation(X).
% r0878 BLLD_45-2019.D99.K3 (compiled)
agree_on_work_stoppage_wage(X) :- both_parties(X), stop_working(X), economic_reasons(X).
% r0879 BLLD_45-2019.D99.K3.a (compiled)
agreed_at_least_minimum_wage(X) :- work_stoppage_wage(X), stop_working_up_to_14_working_days(X), stop_working(X).
% r0880 BLLD_45-2019.D99.K3.b (compiled)
agree_on_work_stoppage_wage(X) :- both_parties(X), stop_working_over_14_working_days(X), stop_working(X).
% r0881 BLLD_45-2019.D99.K3.b (compiled)
must_ensure_first_14_days_stoppage_wage_at_minimum(X) :- both_parties(X), stop_working_over_14_working_days(X), stop_working(X).
% r0882 BLLD_45-2019.D100.K1 (compiled)
must_have_list_and_address_of_contractors_and_workers(X) :- principal_employer(X), use_subcontractor(X).
% r0883 BLLD_45-2019.D100.K1 (compiled)
must_have_list_and_address_of_contractors_and_workers(X) :- principal_employer(X), use_similar_intermediary(X).
% r0884 BLLD_45-2019.D100.K1 (compiled)
must_ensure_contractor_wage_and_safety_compliance(X) :- principal_employer(X), use_subcontractor(X).
% r0885 BLLD_45-2019.D100.K1 (compiled)
must_ensure_contractor_wage_and_safety_compliance(X) :- principal_employer(X), use_similar_intermediary(X).
% r0886 BLLD_45-2019.D100.K2 (compiled)
must_pay_wage(X) :- principal_employer(X), -ensure_other_benefits(X), not pay_wage(X).
% r0887 BLLD_45-2019.D100.K2 (compiled)
must_pay_wage(X) :- principal_employer(X), -ensure_other_benefits(X), -pay_full_wage(X).
% r0888 BLLD_45-2019.D100.K2 (compiled)
must_ensure_benefits(X) :- principal_employer(X), -ensure_other_benefits(X), not pay_wage(X).
% r0889 BLLD_45-2019.D100.K2 (compiled)
must_ensure_benefits(X) :- principal_employer(X), -ensure_other_benefits(X), -pay_full_wage(X).
% r0890 BLLD_45-2019.D100.K2 (compiled)
may_request_subcontractor_compensation(X) :- principal_employer(X), -ensure_other_benefits(X), not pay_wage(X).
% r0891 BLLD_45-2019.D100.K2 (compiled)
may_request_subcontractor_compensation(X) :- principal_employer(X), -ensure_other_benefits(X), -pay_full_wage(X).
% r0892 BLLD_45-2019.D100.K2 (compiled)
may_request_competent_agency_to_settle_dispute(X) :- principal_employer(X), -ensure_other_benefits(X), not pay_wage(X).
% r0893 BLLD_45-2019.D100.K2 (compiled)
may_request_competent_agency_to_settle_dispute(X) :- principal_employer(X), -ensure_other_benefits(X), -pay_full_wage(X).
% r0894 BLLD_45-2019.D101.K1 (compiled)
may_receive_wage_advance(X) :- employee(X), under_agreement(X).
% r0895 BLLD_45-2019.D101.K1 (compiled)
-charged_interest(X) :- employee(X), under_agreement(X).
% r0896 BLLD_45-2019.D101.K2 (compiled)
must_advance_wage_by_days_max_1_month_contract_wage(X) :- employer(X), temporarily_leave_for_civic_duty_from_1_week(X).
% r0897 BLLD_45-2019.D101.K2 (compiled)
must_refund_advanced_amount(X) :- employee(X), temporarily_leave_for_civic_duty_from_1_week(X).
% r0898 BLLD_45-2019.D101.K2 (compiled)
-receive_wage_advance(X) :- employee(X), enlist_under_law_on_military_service(X).
% r0899 BLLD_45-2019.D101.K3 (compiled)
may_receive_advance_at_least_leave_days_wage(X) :- employee(X), take_paid_annual_leave(X).
% r0900 BLLD_45-2019.D102.K1 (compiled)
may_deduct_wage(X) :- employer(X), applies_d129(X), damage_tools(X).
% r0901 BLLD_45-2019.D102.K1 (compiled)
may_deduct_wage(X) :- employer(X), applies_d129(X), damage_equipment(X).
% r0902 BLLD_45-2019.D102.K1 (compiled)
may_deduct_wage(X) :- employer(X), applies_d129(X), damage_employer_assets(X).
% r0903 BLLD_45-2019.D102.K1 (compiled)
may_compensate(X) :- employer(X), applies_d129(X), damage_tools(X).
% r0904 BLLD_45-2019.D102.K1 (compiled)
may_compensate(X) :- employer(X), applies_d129(X), damage_equipment(X).
% r0905 BLLD_45-2019.D102.K1 (compiled)
may_compensate(X) :- employer(X), applies_d129(X), damage_employer_assets(X).
% r0906 BLLD_45-2019.D102.K2 (compiled)
may_know_reason_for_wage_deduction(X) :- employee(X).
% r0907 BLLD_45-2019.D102.K3 (compiled)
forbidden_exceed_30_percent_of_net_monthly_wage(X) :- monthly_wage_deduction_level(X).
% r0909 BLLD_45-2019.D104.K1 (compiled)
bonus(X) :- reward_in_money_assets_or_other_forms(X), based_on_business_results_and_work_completion(X).
% r0910 BLLD_45-2019.D104.K2 (compiled)
decide_bonus_regulations(X) :- employer(X), has_grassroots_employee_representative_org(X), consult_grassroots_employee_representative_org(X).
% r0911 BLLD_45-2019.D104.K2 (compiled)
publicly_announce_bonus_regulations(X) :- employer(X), has_grassroots_employee_representative_org(X), consult_grassroots_employee_representative_org(X), at_workplace(X).
% r0912 BLLD_45-2019.D105.K1 (compiled)
up_to_8_hours_per_day(X) :- normal_working_hours(X).
% r0913 BLLD_45-2019.D105.K1 (compiled)
up_to_48_hours_per_week(X) :- normal_working_hours(X).
% r0914 BLLD_45-2019.D105.K2 (compiled)
may_stipulate_working_hours_by_day_or_week(X) :- employer(X).
% r0915 BLLD_45-2019.D105.K2 (compiled)
must_notify_employees(X) :- employer(X).
% r0916 BLLD_45-2019.D105.K2 (compiled)
up_to_10_hours_per_day(X) :- normal_working_hours(X), on_a_weekly_basis(X).
% r0917 BLLD_45-2019.D105.K2 (compiled)
up_to_48_hours_per_week(X) :- normal_working_hours(X), on_a_weekly_basis(X).
% r0918 BLLD_45-2019.D105.K2 (compiled)
encourage_40_hour_workweek(X) :- state(X).
% r0919 BLLD_45-2019.D105.K3 (compiled)
must_ensure_working_time_limits_for_hazardous_factors(X) :- employer(X), under_national_standards_and_relevant_laws(X).
% r0920 BLLD_45-2019.D106 (compiled)
calculated_from_22_to_6_next_morning(X) :- night_working_hours(X).
% r0921 BLLD_45-2019.D107.K1 (compiled)
overtime_working_hours(X) :- work_outside_normal_hours_under_law(X).
% r0922 BLLD_45-2019.D107.K1 (compiled)
overtime_working_hours(X) :- work_outside_normal_hours_under_cba(X).
% r0923 BLLD_45-2019.D107.K1 (compiled)
overtime_working_hours(X) :- work_outside_normal_hours_under_internal_rules(X).
% r0924 BLLD_45-2019.D107.K3.a (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), produce_textile_garment_leather_electronics(X).
% r0925 BLLD_45-2019.D107.K3.a (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), process_for_export_textile_garment_electronics(X).
% r0926 BLLD_45-2019.D107.K3.a (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), process_agriculture_forestry_fishery_salt(X).
% r0927 BLLD_45-2019.D107.K3.b (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), produce_supply_electricity_telecom_oil_water(X).
% r0928 BLLD_45-2019.D107.K3.c (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), handle_work_requiring_highly_skilled_labor(X), -supply_sufficiently_and_timely(X).
% r0929 BLLD_45-2019.D107.K3.d (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), handle_urgent_seasonal_work(X).
% r0930 BLLD_45-2019.D107.K3.d (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), handle_unforeseen_work_due_to_objective_factors(X).
% r0931 BLLD_45-2019.D107.K3.dd (compiled_child_or)
may_employ_workers_overtime_up_to_300_hours_per_year(X) :- employer(X), other_cases_prescribed_by_government(X).
% r0932 BLLD_45-2019.D107.K4 (compiled)
must_notify_provincial_labor_agency_in_writing(X) :- employer(X), organize_overtime(X), applies_d107_k3(X).
% r0933 BLLD_45-2019.D108.K1 (compiled_child_or)
may_request_overtime_without_hour_limit(X) :- employer(X), execute_defense_security_mobilization_order(X), under_provisions_of_law(X).
% r0934 BLLD_45-2019.D108.K1 (compiled_child_or)
forbidden_refuse(X) :- employee(X), execute_defense_security_mobilization_order(X), under_provisions_of_law(X).
% r0935 BLLD_45-2019.D108.K2 (compiled)
protect_life_and_property_in_disasters(X) :- employer(X), perform_tasks(X), not risk_to_life_or_health_under_osh_law(X).
% r0936 BLLD_45-2019.D109.K1 (compiled)
may_rest_break_at_least_30_consecutive_minutes(X) :- employee(X), work_at_least_6_hours_per_day(X), under_working_hours(X), applies_d105(X).
% r0937 BLLD_45-2019.D109.K1 (compiled)
may_rest_break_at_least_45_consecutive_minutes(X) :- employee(X), work_at_night(X).
% r0938 BLLD_45-2019.D109.K1 (compiled)
included_in_working_hours(X) :- rest_break_time(X), work_continuously_for_at_least_6_hours(X), on_a_shift_basis(X).
% r0939 BLLD_45-2019.D109.K2 (compiled)
arrange_rest_breaks(X) :- employer(X), in_addition_to_rest_period(X), applies_d109_k1(X).
% r0940 BLLD_45-2019.D109.K2 (compiled)
specify_in_internal_labor_regulations(X) :- employer(X), in_addition_to_rest_period(X), applies_d109_k1(X).
% r0941 BLLD_45-2019.D110 (compiled)
may_rest_at_least_12_hours(X) :- employee(X), work_in_shifts(X), transfer_to_another_shift(X).
% r0942 BLLD_45-2019.D111.K1 (compiled)
may_rest_at_least_24_consecutive_hours(X) :- employee(X), each_week(X).
% r0943 BLLD_45-2019.D111.K1 (compiled)
must_ensure_average_at_least_4_rest_days_per_month(X) :- employer(X), special_case(X), -work_cycle_allows_weekly_rest(X).
% r0944 BLLD_45-2019.D111.K2 (compiled)
may_schedule_weekly_rest_days(X) :- employer(X).
% r0945 BLLD_45-2019.D111.K2 (compiled)
must_specify_in_internal_labor_regulations(X) :- employer(X).
% r0946 BLLD_45-2019.D111.K3 (compiled)
may_take_compensatory_rest_on_next_working_day(X) :- employee(X), weekly_rest_day_coincides_with_holiday(X), applies_d112_k1(X).
% r0947 BLLD_45-2019.D112.K1.d (compiled_child_or)
may_take_leave_from_work(X) :- employee(X), international_labor_day_holiday_1_day(X).
% r0948 BLLD_45-2019.D112.K1.d (compiled_child_or)
may_receive_full_salary(X) :- employee(X), international_labor_day_holiday_1_day(X).
% r0949 BLLD_45-2019.D112.K1.a (compiled)
may_solar_new_year_holiday_1_day(X) :- employee(X).
% r0950 BLLD_45-2019.D112.K1.b (compiled)
may_lunar_new_year_holiday_5_days(X) :- employee(X).
% r0951 BLLD_45-2019.D112.K1.c (compiled)
may_victory_day_holiday_1_day(X) :- employee(X).
% r0952 BLLD_45-2019.D112.K1.dd (compiled)
may_national_day_holiday_2_days(X) :- employee(X).
% r0953 BLLD_45-2019.D112.K1.e (compiled)
may_hung_kings_commemoration_holiday_1_day(X) :- employee(X).
% r0954 BLLD_45-2019.D112.K2 (compiled)
may_take_extra_traditional_new_year_holiday_1_day(X) :- foreign_worker(X), work(X), in_vietnam(X).
% r0955 BLLD_45-2019.D112.K2 (compiled)
may_take_extra_home_country_national_day_holiday_1_day(X) :- foreign_worker(X), work(X), in_vietnam(X).
% r0956 BLLD_45-2019.D112.K3 (compiled)
decide_specific_days_off(X) :- prime_minister(X), annually(X), based_on_practical_conditions(X), applies_d112_k1_b(X).
% r0957 BLLD_45-2019.D112.K3 (compiled)
decide_specific_days_off(X) :- prime_minister(X), annually(X), based_on_practical_conditions(X), applies_d112_k1_dd(X).
% r0958 BLLD_45-2019.D113.K1 (compiled)
may_take_paid_annual_leave(X) :- employee(X), work_full_12_months(X).
% r0959 BLLD_45-2019.D113.K1.a (compiled)
may_annual_leave_12_working_days(X) :- employee(X), under_normal_working_conditions(X).
% r0960 BLLD_45-2019.D113.K1.b (compiled)
may_annual_leave_14_working_days(X) :- employee(X), minor_employee(X).
% r0961 BLLD_45-2019.D113.K1.b (compiled)
may_annual_leave_14_working_days(X) :- employee(X), disabled_employee(X).
% r0962 BLLD_45-2019.D113.K1.b (compiled)
may_annual_leave_14_working_days(X) :- employee(X), do_heavy_hazardous_dangerous_work(X).
% r0963 BLLD_45-2019.D113.K1.c (compiled)
may_annual_leave_16_working_days(X) :- employee(X), do_particularly_heavy_hazardous_dangerous_work(X).
% r0964 BLLD_45-2019.D113.K2 (compiled)
proportional_to_number_of_working_months(X) :- number_of_annual_leave_days(X), -work_full_12_months(X).
% r0965 BLLD_45-2019.D113.K3 (compiled)
receive_wage_for_untaken_leave_days(X) :- cease_employment(X), not take_paid_annual_leave(X).
% r0966 BLLD_45-2019.D113.K3 (compiled)
receive_wage_for_untaken_leave_days(X) :- cease_employment(X), -take_all_annual_leave_days(X).
% r0967 BLLD_45-2019.D113.K3 (compiled)
receive_wage_for_untaken_leave_days(X) :- lose_job(X), not take_paid_annual_leave(X).
% r0968 BLLD_45-2019.D113.K3 (compiled)
receive_wage_for_untaken_leave_days(X) :- lose_job(X), -take_all_annual_leave_days(X).
% r0969 BLLD_45-2019.D113.K4 (compiled)
must_stipulate_annual_leave_schedule(X) :- employer(X), consult_employees(X).
% r0970 BLLD_45-2019.D113.K4 (compiled)
must_notify_employees_in_advance(X) :- employer(X).
% r0971 BLLD_45-2019.D113.K4 (compiled)
may_agree_with_employer(X) :- employee(X).
% r0972 BLLD_45-2019.D113.K4 (compiled)
may_take_annual_leave_in_multiple_installments(X) :- employee(X).
% r0973 BLLD_45-2019.D113.K4 (compiled)
may_combine_annual_leave_up_to_3_years(X) :- employee(X).
% r0974 BLLD_45-2019.D113.K5 (compiled)
may_receive_wage_advance(X) :- employee(X), take_paid_annual_leave(X), -reach_wage_payment_period(X).
% r0975 BLLD_45-2019.D113.K6 (compiled)
may_add_travel_time_beyond_annual_leave_from_day_3(X) :- employee(X), take_paid_annual_leave(X), round_trip_travel_days_exceed_2_days(X), travel_by_road(X).
% r0976 BLLD_45-2019.D113.K6 (compiled)
may_add_travel_time_beyond_annual_leave_from_day_3(X) :- employee(X), take_paid_annual_leave(X), round_trip_travel_days_exceed_2_days(X), travel_by_railway(X).
% r0977 BLLD_45-2019.D113.K6 (compiled)
may_add_travel_time_beyond_annual_leave_from_day_3(X) :- employee(X), take_paid_annual_leave(X), round_trip_travel_days_exceed_2_days(X), travel_by_waterway(X).
% r0978 BLLD_45-2019.D113.K6 (compiled)
may_counted_for_only_one_leave_per_year(X) :- employee(X), take_paid_annual_leave(X), round_trip_travel_days_exceed_2_days(X), travel_by_road(X).
% r0979 BLLD_45-2019.D113.K6 (compiled)
may_counted_for_only_one_leave_per_year(X) :- employee(X), take_paid_annual_leave(X), round_trip_travel_days_exceed_2_days(X), travel_by_railway(X).
% r0980 BLLD_45-2019.D113.K6 (compiled)
may_counted_for_only_one_leave_per_year(X) :- employee(X), take_paid_annual_leave(X), round_trip_travel_days_exceed_2_days(X), travel_by_waterway(X).
% r0981 BLLD_45-2019.D114 (compiled)
may_increase_annual_leave_by_1_day(X) :- employee(X), work_every_full_5_years_for_one_employer(X), applies_d113_k1(X).
% r0982 BLLD_45-2019.D115.K1 (compiled)
may_take_personal_leave(X) :- employee(X).
% r0983 BLLD_45-2019.D115.K1 (compiled)
may_receive_full_salary(X) :- employee(X).
% r0984 BLLD_45-2019.D115.K1 (compiled)
must_notify(X) :- employee(X).
% r0985 BLLD_45-2019.D115.K1.a (compiled)
may_take_3_days_leave(X) :- employee(X), marry(X).
% r0986 BLLD_45-2019.D115.K1.b (compiled)
may_take_1_day_leave(X) :- employee(X), biological_or_adopted_child_marries(X).
% r0987 BLLD_45-2019.D115.K1.c (compiled)
may_take_3_days_leave(X) :- employee(X), parent_parent_in_law_spouse_or_child_dies(X).
% r0988 BLLD_45-2019.D115.K2 (compiled)
may_take_1_day_unpaid_leave(X) :- employee(X), grandparent_or_sibling_dies(X).
% r0989 BLLD_45-2019.D115.K2 (compiled)
may_take_1_day_unpaid_leave(X) :- employee(X), parent_marries(X).
% r0990 BLLD_45-2019.D115.K2 (compiled)
may_take_1_day_unpaid_leave(X) :- employee(X), sibling_marries(X).
% r0991 BLLD_45-2019.D115.K2 (compiled)
must_notify(X) :- employee(X), grandparent_or_sibling_dies(X).
% r0992 BLLD_45-2019.D115.K2 (compiled)
must_notify(X) :- employee(X), parent_marries(X).
% r0993 BLLD_45-2019.D115.K2 (compiled)
must_notify(X) :- employee(X), sibling_marries(X).
% r0994 BLLD_45-2019.D115.K3 (compiled)
may_agree_with_employer(X) :- employee(X).
% r0995 BLLD_45-2019.D115.K3 (compiled)
may_take_unpaid_leave(X) :- employee(X).
% r0996 BLLD_45-2019.D116 (compiled)
specify_working_hours_and_rest_periods(X) :- managing_ministries_and_sectors(X), for_jobs_of_special_nature(X), reach_agreement_with_molisa(X).
% r0997 BLLD_45-2019.D116 (compiled)
must_comply_with_regulations(X) :- managing_ministries_and_sectors(X), for_jobs_of_special_nature(X), reach_agreement_with_molisa(X).
% r0998 BLLD_45-2019.D117 (compiled)
labor_discipline(X) :- regulations_on_compliance(X), promulgate(X), in_internal_labor_regulations(X), prescribe(X).
% r0999 BLLD_45-2019.D118.K1 (compiled)
must_issue_internal_labor_regulations(X) :- employer(X).
% r1000 BLLD_45-2019.D118.K1 (compiled)
must_in_writing(X) :- internal_labor_regulations(X), employ_at_least_10_employees(X).
% r1001 BLLD_45-2019.D118.K2 (compiled)
forbidden_contrary_to_labor_law_and_relevant_laws(X) :- internal_labor_regulations_content(X).
% r1002 BLLD_45-2019.D118.K2.a (compiled)
working_hours_and_rest_periods(X) :- internal_labor_regulations(X).
% r1003 BLLD_45-2019.D118.K2.b (compiled)
workplace_order(X) :- internal_labor_regulations(X).
% r1004 BLLD_45-2019.D118.K2.c (compiled)
occupational_safety_and_health(X) :- internal_labor_regulations(X).
% r1005 BLLD_45-2019.D118.K2.d (compiled)
prevent_and_combat_workplace_sexual_harassment(X) :- internal_labor_regulations(X).
% r1006 BLLD_45-2019.D118.K2.d (compiled)
procedures_to_handle_workplace_sexual_harassment(X) :- internal_labor_regulations(X).
% r1007 BLLD_45-2019.D118.K2.dd (compiled)
protect_assets_secrets_and_intellectual_property(X) :- internal_labor_regulations(X).
% r1008 BLLD_45-2019.D118.K2.e (compiled)
cases_of_temporary_transfer_to_other_work(X) :- internal_labor_regulations(X).
% r1009 BLLD_45-2019.D118.K2.g (compiled)
labor_discipline_violations(X) :- internal_labor_regulations(X).
% r1010 BLLD_45-2019.D118.K2.g (compiled)
forms_of_labor_discipline(X) :- internal_labor_regulations(X).
% r1011 BLLD_45-2019.D118.K2.h (compiled)
material_liability(X) :- internal_labor_regulations(X).
% r1012 BLLD_45-2019.D118.K2.i (compiled)
person_authorized_to_handle_labor_discipline(X) :- internal_labor_regulations(X).
% r1013 BLLD_45-2019.D118.K3 (compiled)
must_consult_grassroots_employee_representative_org(X) :- employer(X), has_grassroots_employee_representative_org(X), issue_internal_labor_regulations(X).
% r1014 BLLD_45-2019.D118.K3 (compiled)
must_consult_grassroots_employee_representative_org(X) :- employer(X), has_grassroots_employee_representative_org(X), amend_internal_labor_regulations(X).
% r1015 BLLD_45-2019.D118.K3 (compiled)
must_consult_grassroots_employee_representative_org(X) :- employer(X), has_grassroots_employee_representative_org(X), supplement_internal_labor_regulations(X).
% r1016 BLLD_45-2019.D118.K4 (compiled)
must_notified(X) :- internal_labor_regulations(X).
% r1017 BLLD_45-2019.D118.K4 (compiled)
must_posted(X) :- main_contents(X), at_necessary_places_at_workplace(X).
% r1018 BLLD_45-2019.D119.K1 (compiled)
must_register_internal_labor_regulations(X) :- employer(X), employ_at_least_10_employees(X), at_business_registration_provincial_labor_agency(X).
% r1019 BLLD_45-2019.D119.K2 (compiled)
must_submit_labor_regulations_registration_dossier(X) :- employer(X), within_10_days_of_issuing_labor_regulations(X).
% r1020 BLLD_45-2019.D119.K3 (compiled)
notify(X) :- provincial_labor_agency(X), within_7_working_days_of_receiving_reg_dossier(X), contain_provisions_contrary_to_law(X).
% r1021 BLLD_45-2019.D119.K3 (compiled)
instruct_to_amend_supplement_and_re_register(X) :- provincial_labor_agency(X), within_7_working_days_of_receiving_reg_dossier(X), contain_provisions_contrary_to_law(X).
% r1022 BLLD_45-2019.D119.K4 (compiled)
send_registered_regulations_to_local_labor_agency(X) :- employer(X), have_branches_or_units_in_different_localities(X).
% r1023 BLLD_45-2019.D119.K5 (compiled)
may_authorize_district_to_register_labor_regulations(X) :- provincial_labor_agency(X), based_on_specific_conditions(X).
% r1024 BLLD_45-2019.D122.K1.a (compiled)
must_prove_fault(X) :- employer(X).
% r1026 BLLD_45-2019.D122.K1.c (compiled)
must_be_present(X) :- employee(X).
% r1027 BLLD_45-2019.D122.K1.c (compiled)
may_defend_oneself(X) :- employee(X).
% r1028 BLLD_45-2019.D122.K1.c (compiled)
may_request_lawyer_or_rep_org_defense(X) :- employee(X).
% r1029 BLLD_45-2019.D122.K1.c (compiled)
must_have_participation_of_legal_representative(X) :- employee(X), aged_under_15(X).
% r1030 BLLD_45-2019.D122.K1.d (compiled)
must_recorded_in_minutes(X) :- labor_discipline_handling(X).
% r1031 BLLD_45-2019.D122.K2 (compiled)
forbidden_apply_multiple_forms_of_labor_discipline(X) :- single_labor_discipline_violation(X).
% r1032 BLLD_45-2019.D122.K3 (compiled)
apply_highest_discipline_for_heaviest_violation(X) :- commit_multiple_labor_discipline_violations(X).
% r1033 BLLD_45-2019.D122.K4.a (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- take_sick_leave(X).
% r1034 BLLD_45-2019.D122.K4.a (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- take_convalescence_leave(X).
% r1035 BLLD_45-2019.D122.K4.a (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- take_leave_with_employer_consent(X).
% r1036 BLLD_45-2019.D122.K4.b (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- held_in_custody(X).
% r1037 BLLD_45-2019.D122.K4.b (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- temporarily_detained(X).
% r1038 BLLD_45-2019.D122.K4.c (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- await_violation_investigation_result(X).
% r1039 BLLD_45-2019.D122.K4.d (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- pregnant(X).
% r1040 BLLD_45-2019.D122.K4.d (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- on_maternity_leave(X).
% r1041 BLLD_45-2019.D122.K4.d (compiled_child_or)
forbidden_handle_labor_discipline_violation(X) :- raise_child_under_12_months(X).
% r1042 BLLD_45-2019.D122.K5 (compiled)
-handle_labor_discipline_violation(X) :- suffer_mental_illness(X).
% r1043 BLLD_45-2019.D122.K5 (compiled)
-handle_labor_discipline_violation(X) :- suffer_illness_losing_cognition_or_control(X).
% r1044 BLLD_45-2019.D122.K6 (compiled)
prescribe_labor_discipline_handling_procedures(X) :- government(X).
% r1046 BLLD_45-2019.D123.K1 (compiled)
labor_discipline_statute_of_limitations_12_months(X) :- violation_related_to_finance_assets_secrets(X).
% r1047 BLLD_45-2019.D123.K2 (compiled)
may_extend_statute_of_limitations(X) :- period_expires(X), statute_of_limitations_expires(X).
% r1048 BLLD_45-2019.D123.K2 (compiled)
may_handle_labor_discipline_violation(X) :- period_expires(X), statute_of_limitations_expires(X).
% r1049 BLLD_45-2019.D123.K2 (compiled)
up_to_60_days_from_end_of_period(X) :- period_expires(X), statute_of_limitations_expires(X).
% r1050 BLLD_45-2019.D123.K2 (compiled)
may_extend_statute_of_limitations(X) :- period_expires(X), statute_of_limitations_remains(X), -full_60_days(X), applies_d122_k4(X).
% r1051 BLLD_45-2019.D123.K2 (compiled)
may_handle_labor_discipline_violation(X) :- period_expires(X), statute_of_limitations_remains(X), -full_60_days(X), applies_d122_k4(X).
% r1052 BLLD_45-2019.D123.K2 (compiled)
up_to_60_days_from_end_of_period(X) :- period_expires(X), statute_of_limitations_remains(X), -full_60_days(X), applies_d122_k4(X).
% r1053 BLLD_45-2019.D123.K3 (compiled)
must_issue_labor_discipline_decision_within_time_limit(X) :- employer(X).
% r1058 BLLD_45-2019.D125.K1 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), at_workplace(X), commit_theft(X).
% r1059 BLLD_45-2019.D125.K1 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), at_workplace(X), commit_embezzlement(X).
% r1060 BLLD_45-2019.D125.K1 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), at_workplace(X), commit_gambling(X).
% r1061 BLLD_45-2019.D125.K1 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), at_workplace(X), intentionally_inflict_injury(X).
% r1062 BLLD_45-2019.D125.K1 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), at_workplace(X), use_drugs(X).
% r1063 BLLD_45-2019.D125.K2 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), disclose(X).
% r1064 BLLD_45-2019.D125.K2 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), infringe_intellectual_property_rights(X).
% r1065 BLLD_45-2019.D125.K2 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), cause_serious_damage_to_assets_or_interests(X).
% r1066 BLLD_45-2019.D125.K2 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), threaten_particularly_serious_damage(X).
% r1067 BLLD_45-2019.D125.K2 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), sexual_harassment_at_workplace_in_regulations(X).
% r1068 BLLD_45-2019.D125.K3 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), repeat_violation(X), during_period_pending_discipline_expungement(X), disciplined_by_extending_wage_increase_period(X).
% r1069 BLLD_45-2019.D125.K3 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), repeat_violation(X), during_period_pending_discipline_expungement(X), disciplined_by_demotion(X).
% r1070 BLLD_45-2019.D125.K4 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), -have_justifiable_reason(X), arbitrarily_abandon_work_5_days_in_30_days(X).
% r1071 BLLD_45-2019.D125.K4 (compiled_child_or)
may_apply_dismissal_discipline(X) :- employer(X), -have_justifiable_reason(X), arbitrarily_abandon_work_20_days_in_365_days(X).
% r1072 BLLD_45-2019.D125.K3 (compiled)
repeat_violation(X) :- employee(X), repeat_disciplined_violation(X), not have_discipline_expunged(X), applies_d126(X).
% r1077 BLLD_45-2019.D126.K1 (compiled)
have_discipline_expunged(X) :- employee(X), -continue_to_violate_labor_discipline(X), reprimanded_after_3_months(X).
% r1078 BLLD_45-2019.D126.K1 (compiled)
have_discipline_expunged(X) :- employee(X), -continue_to_violate_labor_discipline(X), extend_wage_increase_period_after_6_months(X).
% r1079 BLLD_45-2019.D126.K1 (compiled)
have_discipline_expunged(X) :- employee(X), -continue_to_violate_labor_discipline(X), disciplined_by_demotion_after_3_years(X).
% r1080 BLLD_45-2019.D126.K2 (compiled)
may_considered_for_term_reduction(X) :- employee(X), disciplined_by_extending_wage_increase_period(X), serve_half_of_term(X), show_improvement(X).
% r1089 BLLD_45-2019.D128.K1 (compiled)
may_suspend_from_work(X) :- employer(X), violation_case_has_complex_circumstances(X), deem_continued_work_hinders_verification(X).
% r1090 BLLD_45-2019.D128.K1 (compiled)
may_implemented(X) :- suspend_from_work(X), consult_grassroots_employee_representative_org(X).
% r1091 BLLD_45-2019.D128.K2 (compiled)
forbidden_exceed_15_days(X) :- work_suspension_term(X).
% r1092 BLLD_45-2019.D128.K2 (compiled)
forbidden_exceed_90_days(X) :- work_suspension_term(X), special_case(X).
% r1093 BLLD_45-2019.D128.K2 (compiled)
may_receive_50_percent_wage_advance_before_suspension(X) :- employee(X), during_work_suspension(X).
% r1094 BLLD_45-2019.D128.K2 (compiled)
must_reinstated_to_work(X) :- employer(X), work_suspension_term_expires(X).
% r1095 BLLD_45-2019.D128.K3 (compiled)
may_neg_refund_advanced_amount(X) :- employee(X), handle_labor_discipline_violation(X).
% r1096 BLLD_45-2019.D128.K4 (compiled)
may_pay_full_wage_for_work_suspension_period(X) :- employee(X), not handle_labor_discipline_violation(X).
% r1097 BLLD_45-2019.D129.K1 (compiled)
must_compensate(X) :- employee(X), damage_tools_or_equipment(X), under_provisions_of_law(X).
% r1098 BLLD_45-2019.D129.K1 (compiled)
must_compensate(X) :- employee(X), damage_tools_or_equipment(X), under_internal_regulations_of_employer(X).
% r1099 BLLD_45-2019.D129.K1 (compiled)
must_compensate(X) :- employee(X), cause_other_damage_to_employer_assets(X), under_provisions_of_law(X).
% r1100 BLLD_45-2019.D129.K1 (compiled)
must_compensate(X) :- employee(X), cause_other_damage_to_employer_assets(X), under_internal_regulations_of_employer(X).
% r1101 BLLD_45-2019.D129.K1 (compiled)
must_compensate_up_to_3_months_salary(X) :- employee(X), cause_minor_damage_up_to_10_months_minimum_wage(X), negligent(X).
% r1102 BLLD_45-2019.D129.K1 (compiled)
have_wage_deducted_monthly(X) :- employee(X), cause_minor_damage_up_to_10_months_minimum_wage(X), negligent(X).
% r1103 BLLD_45-2019.D129.K2 (compiled)
must_compensate_partially_or_fully(X) :- employee(X), at_market_price_or_under_labor_regulations(X), lose_tools(X).
% r1104 BLLD_45-2019.D129.K2 (compiled)
must_compensate_partially_or_fully(X) :- employee(X), at_market_price_or_under_labor_regulations(X), lose_equipment(X).
% r1105 BLLD_45-2019.D129.K2 (compiled)
must_compensate_partially_or_fully(X) :- employee(X), at_market_price_or_under_labor_regulations(X), lose_employer_assets(X).
% r1106 BLLD_45-2019.D129.K2 (compiled)
must_compensate_partially_or_fully(X) :- employee(X), at_market_price_or_under_labor_regulations(X), lose_other_assets_assigned_by_employer(X).
% r1107 BLLD_45-2019.D129.K2 (compiled)
must_compensate_partially_or_fully(X) :- employee(X), at_market_price_or_under_labor_regulations(X), consume_materials_exceeding_permitted_norm(X).
% r1108 BLLD_45-2019.D129.K2 (compiled)
must_compensate(X) :- employee(X), have_responsibility_contract(X), under_responsibility_contract(X).
% r1109 BLLD_45-2019.D129.K2 (compiled)
may_neg_compensate(X) :- employee(X), due_to_force_majeure_or_unforeseen_disaster(X).
% r1110 BLLD_45-2019.D130.K1 (compiled)
must_based_on_fault(X) :- consider_and_decide_damage_compensation_level(X).
% r1111 BLLD_45-2019.D130.K1 (compiled)
must_based_on_actual_extent_of_damage(X) :- consider_and_decide_damage_compensation_level(X).
% r1112 BLLD_45-2019.D130.K1 (compiled)
must_based_on_family_personal_and_asset_circumstances(X) :- consider_and_decide_damage_compensation_level(X).
% r1113 BLLD_45-2019.D131 (compiled)
may_lodge_complaint_with_employer(X) :- person(X), -consider_satisfactory(X), handle_labor_discipline_violation(X).
% r1114 BLLD_45-2019.D131 (compiled)
may_lodge_complaint_with_employer(X) :- person(X), -consider_satisfactory(X), suspended_from_work(X).
% r1115 BLLD_45-2019.D131 (compiled)
may_lodge_complaint_with_employer(X) :- person(X), -consider_satisfactory(X), compensate_under_material_liability_regime(X).
% r1116 BLLD_45-2019.D131 (compiled)
may_lodge_complaint_with_competent_authority(X) :- person(X), -consider_satisfactory(X), handle_labor_discipline_violation(X).
% r1117 BLLD_45-2019.D131 (compiled)
may_lodge_complaint_with_competent_authority(X) :- person(X), -consider_satisfactory(X), suspended_from_work(X).
% r1118 BLLD_45-2019.D131 (compiled)
may_lodge_complaint_with_competent_authority(X) :- person(X), -consider_satisfactory(X), compensate_under_material_liability_regime(X).
% r1119 BLLD_45-2019.D131 (compiled)
may_request_labor_dispute_settlement(X) :- person(X), -consider_satisfactory(X), under_legally_prescribed_procedures(X), handle_labor_discipline_violation(X).
% r1120 BLLD_45-2019.D131 (compiled)
may_request_labor_dispute_settlement(X) :- person(X), -consider_satisfactory(X), under_legally_prescribed_procedures(X), suspended_from_work(X).
% r1121 BLLD_45-2019.D131 (compiled)
may_request_labor_dispute_settlement(X) :- person(X), -consider_satisfactory(X), under_legally_prescribed_procedures(X), compensate_under_material_liability_regime(X).
% r1122 BLLD_45-2019.D131 (compiled)
prescribe_details(X) :- government(X).
% r1123 BLLD_45-2019.D132 (compiled)
must_implement_law_on_occupational_safety_and_health(X) :- employer_employee_and_related_entities(X).
% r1124 BLLD_45-2019.D133.K1 (compiled)
decide_national_osh_program(X) :- government(X).
% r1125 BLLD_45-2019.D133.K2 (compiled)
submit_local_osh_program_to_people_council(X) :- provincial_peoples_committee(X).
% r1126 BLLD_45-2019.D133.K2 (compiled)
integrate_into_socio_economic_development_plan(X) :- provincial_peoples_committee(X).
% r1127 BLLD_45-2019.D134.K1 (compiled)
must_fully_implement_solutions(X) :- employer(X), at_workplace(X).
% r1128 BLLD_45-2019.D134.K1 (compiled)
must_ensure_occupational_safety_and_health(X) :- employer(X), at_workplace(X).
% r1129 BLLD_45-2019.D134.K2 (compiled)
must_comply_with_regulations(X) :- employee(X).
% r1130 BLLD_45-2019.D134.K2 (compiled)
must_comply_with_internal_rules(X) :- employee(X).
% r1131 BLLD_45-2019.D134.K2 (compiled)
must_comply_with_procedures(X) :- employee(X).
% r1132 BLLD_45-2019.D134.K2 (compiled)
must_comply_with_osh_requirements(X) :- employee(X).
% r1133 BLLD_45-2019.D134.K2 (compiled)
must_comply_with_law(X) :- employee(X).
% r1134 BLLD_45-2019.D134.K2 (compiled)
must_master_knowledge_skills_on_workplace_osh_measures(X) :- employee(X).
% r1135 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_recruitment(X) :- employer(X).
% r1136 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_assignment(X) :- employer(X).
% r1137 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_job_arrangement(X) :- employer(X).
% r1138 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_training(X) :- employer(X).
% r1139 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_working_hours(X) :- employer(X).
% r1140 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_rest_periods(X) :- employer(X).
% r1141 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_wages(X) :- employer(X).
% r1142 BLLD_45-2019.D136.K1 (compiled)
must_ensure_gender_equality_in_other_benefits(X) :- employer(X).
% r1143 BLLD_45-2019.D136.K2 (compiled)
must_consult_female_employees_or_representatives(X) :- employer(X), decide_matters_on_womens_rights_and_interests(X).
% r1144 BLLD_45-2019.D136.K3 (compiled)
must_ensure_adequate_bathrooms_and_toilets(X) :- employer(X), at_workplace(X).
% r1145 BLLD_45-2019.D136.K4 (compiled)
must_assist(X) :- employer(X).
% r1146 BLLD_45-2019.D136.K4 (compiled)
must_support(X) :- employer(X).
% r1147 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_night_work(X) :- employer(X), pregnant_from_7th_month(X).
% r1148 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_night_work(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_highland_areas(X).
% r1149 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_night_work(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_deep_lying_areas(X).
% r1150 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_night_work(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_remote_areas(X).
% r1151 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_night_work(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_border_areas(X).
% r1152 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_night_work(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_island_areas(X).
% r1153 BLLD_45-2019.D137.K1.b (compiled_child_or)
forbidden_employ_workers_for_night_work(X) :- employer(X), raise_child_under_12_months(X), not consent(X).
% r1154 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_overtime(X) :- employer(X), pregnant_from_7th_month(X).
% r1155 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_overtime(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_highland_areas(X).
% r1156 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_overtime(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_deep_lying_areas(X).
% r1157 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_overtime(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_remote_areas(X).
% r1158 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_overtime(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_border_areas(X).
% r1159 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_employ_workers_for_overtime(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_island_areas(X).
% r1160 BLLD_45-2019.D137.K1.b (compiled_child_or)
forbidden_employ_workers_for_overtime(X) :- employer(X), raise_child_under_12_months(X), not consent(X).
% r1161 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_send_on_distant_business_trip(X) :- employer(X), pregnant_from_7th_month(X).
% r1162 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_send_on_distant_business_trip(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_highland_areas(X).
% r1163 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_send_on_distant_business_trip(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_deep_lying_areas(X).
% r1164 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_send_on_distant_business_trip(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_remote_areas(X).
% r1165 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_send_on_distant_business_trip(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_border_areas(X).
% r1166 BLLD_45-2019.D137.K1.a (compiled_child_or)
forbidden_send_on_distant_business_trip(X) :- employer(X), pregnant_from_6th_month(X), work(X), in_island_areas(X).
% r1167 BLLD_45-2019.D137.K1.b (compiled_child_or)
forbidden_send_on_distant_business_trip(X) :- employer(X), raise_child_under_12_months(X), not consent(X).
% r1168 BLLD_45-2019.D137.K2 (compiled)
may_transfer_to_lighter_safer_work(X) :- female_employee(X), pregnant(X), notify_employer(X), do_heavy_hazardous_or_particularly_heavy_work(X).
% r1169 BLLD_45-2019.D137.K2 (compiled)
may_transfer_to_lighter_safer_work(X) :- female_employee(X), pregnant(X), notify_employer(X), do_work_affecting_reproduction_and_childcare(X).
% r1170 BLLD_45-2019.D137.K2 (compiled)
may_reduce_daily_working_hours_by_1_hour(X) :- female_employee(X), pregnant(X), notify_employer(X), do_heavy_hazardous_or_particularly_heavy_work(X).
% r1171 BLLD_45-2019.D137.K2 (compiled)
may_reduce_daily_working_hours_by_1_hour(X) :- female_employee(X), pregnant(X), notify_employer(X), do_work_affecting_reproduction_and_childcare(X).
% r1172 BLLD_45-2019.D137.K2 (compiled)
-suffer_wage_benefit_cut_until_child_12_months(X) :- female_employee(X), pregnant(X), notify_employer(X), do_heavy_hazardous_or_particularly_heavy_work(X).
% r1173 BLLD_45-2019.D137.K2 (compiled)
-suffer_wage_benefit_cut_until_child_12_months(X) :- female_employee(X), pregnant(X), notify_employer(X), do_work_affecting_reproduction_and_childcare(X).
% r1174 BLLD_45-2019.D137.K3 (compiled)
forbidden_dismiss_employee(X) :- employer(X), not pass_away(X), not court_declared_loss_of_civil_act_capacity(X), not court_declared_missing(X), not court_declared_dead(X), not cease_operations(X), not notified_by_provincial_business_registry(X).
% r1175 BLLD_45-2019.D137.K3 (compiled)
forbidden_unilaterally_terminate_contract_due_to_marriage(X) :- employer(X), not pass_away(X), not court_declared_loss_of_civil_act_capacity(X), not court_declared_missing(X), not court_declared_dead(X), not cease_operations(X), not notified_by_provincial_business_registry(X).
% r1176 BLLD_45-2019.D137.K3 (compiled)
forbidden_unilaterally_terminate_contract_due_to_pregnancy(X) :- employer(X), not pass_away(X), not court_declared_loss_of_civil_act_capacity(X), not court_declared_missing(X), not court_declared_dead(X), not cease_operations(X), not notified_by_provincial_business_registry(X).
% r1177 BLLD_45-2019.D137.K3 (compiled)
forbidden_unilaterally_terminate_due_to_maternity_leave(X) :- employer(X), not pass_away(X), not court_declared_loss_of_civil_act_capacity(X), not court_declared_missing(X), not court_declared_dead(X), not cease_operations(X), not notified_by_provincial_business_registry(X).
% r1178 BLLD_45-2019.D137.K3 (compiled)
forbidden_terminate_due_to_raising_child_under_12_months(X) :- employer(X), not pass_away(X), not court_declared_loss_of_civil_act_capacity(X), not court_declared_missing(X), not court_declared_dead(X), not cease_operations(X), not notified_by_provincial_business_registry(X).
% r1179 BLLD_45-2019.D137.K3 (compiled)
may_given_priority_to_conclude_new_employment_contract(X) :- female_employee(X), expire(X), during_pregnancy_or_childcare_under_12_months(X).
% r1180 BLLD_45-2019.D137.K4 (compiled)
may_take_30_minutes_break_per_day(X) :- female_employee(X), during_menstruation(X).
% r1181 BLLD_45-2019.D137.K4 (compiled)
may_take_60_minutes_break_per_day(X) :- female_employee(X), raise_child_under_12_months(X), during_working_hours(X).
% r1182 BLLD_45-2019.D137.K4 (compiled)
may_receive_full_wage(X) :- break_period(X), under_employment_contract(X).
% r1183 BLLD_45-2019.D138.K1 (compiled)
may_unilaterally_terminate_employment_contract(X) :- female_employee(X), pregnant(X), medical_cert_work_adversely_affects_fetus(X).
% r1184 BLLD_45-2019.D138.K1 (compiled)
may_suspend_employment_contract_performance(X) :- female_employee(X), pregnant(X), medical_cert_work_adversely_affects_fetus(X).
% r1185 BLLD_45-2019.D138.K1 (compiled)
must_notify_with_medical_cert_of_harm_to_fetus(X) :- female_employee(X), unilaterally_terminate_employment_contract(X).
% r1186 BLLD_45-2019.D138.K1 (compiled)
must_notify_with_medical_cert_of_harm_to_fetus(X) :- female_employee(X), suspend_employment_contract_performance(X).
% r1187 BLLD_45-2019.D138.K2 (compiled)
agree_on_contract_suspension_period(X) :- employee(X), suspend_employment_contract_performance(X).
% r1188 BLLD_45-2019.D138.K2 (compiled)
must_at_least_equal_to_prescribed_leave_period(X) :- contract_suspension_period(X), suspend_employment_contract_performance(X).
% r1189 BLLD_45-2019.D138.K2 (compiled)
agree_on_contract_suspension_period(X) :- both_parties(X), -has_medical_prescription_for_leave_period(X).
% r1190 BLLD_45-2019.D139.K1 (compiled)
may_take_6_months_maternity_leave(X) :- female_employee(X).
% r1191 BLLD_45-2019.D139.K1 (compiled)
prenatal_leave_up_to_2_months(X) :- female_employee(X).
% r1192 BLLD_45-2019.D139.K1 (compiled)
may_extra_1_month_leave_for_each_child_from_second(X) :- mother(X), give_birth_to_twins_or_more(X).
% r1193 BLLD_45-2019.D139.K2 (compiled)
may_receive_maternity_benefits(X) :- female_employee(X), on_maternity_leave(X), under_social_insurance_law(X).
% r1194 BLLD_45-2019.D139.K3 (compiled)
may_take_additional_unpaid_leave(X) :- female_employee(X), maternity_leave_period_expires(X), has_demand(X), agree_with_employer(X), applies_d139_k1(X).
% r1195 BLLD_45-2019.D139.K4 (compiled)
may_return_to_work(X) :- female_employee(X), maternity_leave_period_expires(X), take_leave_for_at_least_4_months(X), give_advance_notice(X), obtain_employer_consent(X), medical_cert_early_return_harmless(X), applies_d139_k1(X).
% r1196 BLLD_45-2019.D139.K4 (compiled)
may_receive_maternity_benefits_besides_wage(X) :- female_employee(X), under_social_insurance_law(X).
% r1197 BLLD_45-2019.D139.K5 (compiled)
may_take_leave_with_maternity_benefits(X) :- male_employee(X), wife_gives_birth(X), under_social_insurance_law(X).
% r1198 BLLD_45-2019.D139.K5 (compiled)
may_take_leave_with_maternity_benefits(X) :- employee(X), adopt_child_under_6_months(X), under_social_insurance_law(X).
% r1199 BLLD_45-2019.D139.K5 (compiled)
may_take_leave_with_maternity_benefits(X) :- female_employee(X), act_as_surrogate_mother(X), under_social_insurance_law(X).
% r1200 BLLD_45-2019.D139.K5 (compiled)
may_take_leave_with_maternity_benefits(X) :- employee(X), intended_mother(X), under_social_insurance_law(X).
% r1201 BLLD_45-2019.D140 (compiled)
may_ensure_former_job(X) :- employee(X), return_to_work(X), take_full_leave_period(X), applies_d139_k1(X).
% r1202 BLLD_45-2019.D140 (compiled)
may_ensure_former_job(X) :- employee(X), return_to_work(X), take_full_leave_period(X), applies_d139_k3(X).
% r1203 BLLD_45-2019.D140 (compiled)
may_ensure_former_job(X) :- employee(X), return_to_work(X), take_full_leave_period(X), applies_d139_k5(X).
% r1204 BLLD_45-2019.D140 (compiled)
-suffer_wage_benefit_cut_vs_pre_maternity(X) :- employee(X), return_to_work(X), take_full_leave_period(X), applies_d139_k1(X).
% r1205 BLLD_45-2019.D140 (compiled)
-suffer_wage_benefit_cut_vs_pre_maternity(X) :- employee(X), return_to_work(X), take_full_leave_period(X), applies_d139_k3(X).
% r1206 BLLD_45-2019.D140 (compiled)
-suffer_wage_benefit_cut_vs_pre_maternity(X) :- employee(X), return_to_work(X), take_full_leave_period(X), applies_d139_k5(X).
% r1207 BLLD_45-2019.D140 (compiled)
must_assign_other_job_at_least_pre_maternity_wage(X) :- employer(X), -former_job_available(X).
% r1208 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_to_care_for_sick_child_under_7(X).
% r1209 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_for_prenatal_examination(X).
% r1210 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_for_miscarriage(X).
% r1211 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_for_curettage_or_aspiration(X).
% r1212 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_for_stillbirth(X).
% r1213 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_for_pathological_abortion(X).
% r1214 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_for_contraceptive_measures(X).
% r1215 BLLD_45-2019.D141 (compiled)
may_receive_allowance(X) :- employee(X), under_social_insurance_law(X), leave_for_sterilization(X).
% r1216 BLLD_45-2019.D142.K1 (compiled)
issue_list_of_jobs_affecting_reproduction(X) :- minister_of_labor_invalids_and_social_affairs(X).
% r1217 BLLD_45-2019.D142.K2 (compiled)
must_provide_info_on_job_hazards_and_requirements(X) :- employer(X), employ_in_jobs_affecting_reproduction(X).
% r1218 BLLD_45-2019.D142.K2 (compiled)
make_choice(X) :- employee(X), employ_in_jobs_affecting_reproduction(X).
% r1219 BLLD_45-2019.D142.K2 (compiled)
must_ensure_occupational_safety_and_health(X) :- employer(X), employ_in_jobs_affecting_reproduction(X), under_regulations(X), applies_d142_k1(X).
% r1220 BLLD_45-2019.D143.K1 (compiled)
minor_employee(X) :- employee(X), -aged_18_or_older(X).
% r1221 BLLD_45-2019.D143.K2 (compiled)
forbidden_perform_work(X) :- aged_between_15_and_under_18(X), applies_d147(X).
% r1222 BLLD_45-2019.D143.K2 (compiled)
forbidden_work_at_workplace(X) :- aged_between_15_and_under_18(X), applies_d147(X).
% r1223 BLLD_45-2019.D143.K3 (compiled)
may_perform_light_work_on_molisa_list(X) :- aged_between_13_and_under_15(X).
% r1224 BLLD_45-2019.D143.K4 (compiled)
may_perform_work(X) :- aged_under_13(X), applies_d145_k3(X).
% r1225 BLLD_45-2019.D144.K1 (compiled)
may_perform_work_suitable_for_health(X) :- minor_employee(X).
% r1226 BLLD_45-2019.D144.K1 (compiled)
ensure_physical_mental_personality_development(X) :- minor_employee(X).
% r1227 BLLD_45-2019.D144.K2 (compiled)
must_care_in_various_aspects(X) :- employer(X), employ_minor_workers(X), during_labor_process(X).
% r1228 BLLD_45-2019.D144.K3 (compiled)
must_obtain_parent_or_guardian_consent(X) :- employer(X), employ_minor_workers(X).
% r1229 BLLD_45-2019.D144.K3 (compiled)
must_make_separate_tracking_book(X) :- employer(X), employ_minor_workers(X).
% r1230 BLLD_45-2019.D144.K3 (compiled)
must_fully_record_full_name(X) :- employer(X), employ_minor_workers(X).
% r1231 BLLD_45-2019.D144.K3 (compiled)
must_fully_record_date_of_birth(X) :- employer(X), employ_minor_workers(X).
% r1232 BLLD_45-2019.D144.K3 (compiled)
must_fully_record_current_job(X) :- employer(X), employ_minor_workers(X).
% r1233 BLLD_45-2019.D144.K3 (compiled)
must_fully_record_periodic_health_check_results(X) :- employer(X), employ_minor_workers(X).
% r1234 BLLD_45-2019.D144.K3 (compiled)
must_present_separate_tracking_book(X) :- employer(X), employ_minor_workers(X), request(X).
% r1235 BLLD_45-2019.D144.K4 (compiled)
must_create_opportunities(X) :- employer(X).
% r1236 BLLD_45-2019.D144.K4 (compiled)
may_receive_general_education(X) :- minor_employee(X).
% r1237 BLLD_45-2019.D144.K4 (compiled)
may_receive_vocational_education(X) :- minor_employee(X).
% r1238 BLLD_45-2019.D144.K4 (compiled)
may_receive_training(X) :- minor_employee(X).
% r1239 BLLD_45-2019.D144.K4 (compiled)
may_receive_further_training(X) :- minor_employee(X).
% r1240 BLLD_45-2019.D144.K4 (compiled)
may_upgrade_occupational_skills(X) :- minor_employee(X).
% r1241 BLLD_45-2019.D145.K1.a (compiled)
must_enter_written_contract_with_minor_and_legal_rep(X) :- employer(X), employ_person_under_15(X).
% r1242 BLLD_45-2019.D145.K1.b (compiled)
must_arrange_working_hours_without_affecting_study(X) :- employer(X), employ_person_under_15(X).
% r1243 BLLD_45-2019.D145.K1.c (compiled)
must_have_competent_health_cert_suitable_for_work(X) :- employer(X), employ_person_under_15(X).
% r1244 BLLD_45-2019.D145.K1.c (compiled)
must_organize_periodic_health_checks_every_6_months(X) :- employer(X), employ_person_under_15(X).
% r1245 BLLD_45-2019.D145.K1.d (compiled)
must_ensure_age_appropriate_working_conditions_and_osh(X) :- employer(X), employ_person_under_15(X).
% r1246 BLLD_45-2019.D145.K2 (compiled)
may_recruit_person_aged_13_to_under_15_for_light_work(X) :- employer(X), applies_d143_k3(X).
% r1247 BLLD_45-2019.D145.K2 (compiled)
may_employ_person_aged_13_to_under_15_for_light_work(X) :- employer(X), applies_d143_k3(X).
% r1248 BLLD_45-2019.D145.K3 (compiled)
forbidden_recruit_person_aged_under_13(X) :- employer(X), not art_physical_training_and_sports_jobs(X).
% r1249 BLLD_45-2019.D145.K3 (compiled)
forbidden_employ_person_aged_under_13(X) :- employer(X), not art_physical_training_and_sports_jobs(X).
% r1250 BLLD_45-2019.D145.K3 (compiled)
must_obtain_consent_of_provincial_labor_agency(X) :- employer(X), art_physical_training_and_sports_jobs(X), -harm_development_of_person_under_13(X).
% r1251 BLLD_45-2019.D146.K1 (compiled)
forbidden_work_over_4_hours_per_day_and_20_hours_per_week(X) :- aged_under_15(X).
% r1252 BLLD_45-2019.D146.K1 (compiled)
forbidden_work_overtime(X) :- aged_under_15(X).
% r1253 BLLD_45-2019.D146.K1 (compiled)
forbidden_work_at_night(X) :- aged_under_15(X).
% r1254 BLLD_45-2019.D146.K2 (compiled)
forbidden_exceed_8_hours_per_day_and_40_hours_per_week(X) :- working_hours_of_person_aged_15_to_under_18(X).
% r1255 BLLD_45-2019.D146.K2 (compiled)
may_work_overtime(X) :- aged_between_15_and_under_18(X), in_certain_occupations_or_jobs_on_molisa_list(X).
% r1256 BLLD_45-2019.D146.K2 (compiled)
may_work_at_night(X) :- aged_between_15_and_under_18(X), in_certain_occupations_or_jobs_on_molisa_list(X).
% r1257 BLLD_45-2019.D147.K1.a (compiled)
forbidden_carry_heavy_objects_exceeding_minor_physique(X) :- aged_between_15_and_under_18(X).
% r1258 BLLD_45-2019.D147.K1.a (compiled)
forbidden_shoulder_heavy_objects_exceeding_minor_physique(X) :- aged_between_15_and_under_18(X).
% r1259 BLLD_45-2019.D147.K1.a (compiled)
forbidden_lift_heavy_objects_exceeding_minor_physique(X) :- aged_between_15_and_under_18(X).
% r1287 BLLD_45-2019.D148.K1 (compiled)
elderly_employee(X) :- person(X), continue_to_work(X), after_retirement_age(X), applies_d169_k2(X).
% r1288 BLLD_45-2019.D148.K2 (compiled)
may_agree_with_employer(X) :- elderly_employee(X).
% r1289 BLLD_45-2019.D149.K1 (compiled)
may_agree_to_conclude_multiple_definite_term_contracts(X) :- both_parties(X), employ_elderly_workers(X).
% r1290 BLLD_45-2019.D149.K2 (compiled)
may_receive_wage(X) :- elderly_employee(X), receive_pension_under_social_insurance_law(X), work(X), under_new_employment_contract(X), besides_benefits_under_pension_regime(X), under_law_and_employment_contract(X).
% r1291 BLLD_45-2019.D149.K2 (compiled)
may_receive_other_benefits(X) :- elderly_employee(X), receive_pension_under_social_insurance_law(X), work(X), under_new_employment_contract(X), besides_benefits_under_pension_regime(X), under_law_and_employment_contract(X).
% r1292 BLLD_45-2019.D149.K3 (compiled)
forbidden_employ_elderly_in_harmful_heavy_hazardous_work(X) :- not ensure_safe_working_conditions(X).
% r1293 BLLD_45-2019.D149.K4 (compiled)
must_care_for_elderly_employees_health(X) :- employer(X), at_workplace(X).
% r1294 BLLD_45-2019.D150.K1 (compiled)
encourage_seeking_and_expanding_labor_markets(X) :- state(X).
% r1296 BLLD_45-2019.D150.K1 (compiled)
must_comply_with_vietnamese_law(X) :- vietnamese_worker(X), work_abroad(X), not international_treaty_has_other_provisions(X).
% r1297 BLLD_45-2019.D150.K1 (compiled)
must_comply_with_host_country_law(X) :- vietnamese_worker(X), work_abroad(X), not international_treaty_has_other_provisions(X).
% r1298 BLLD_45-2019.D150.K2 (compiled)
must_comply_with_vietnamese_law(X) :- vietnamese_citizen(X), work_for_foreign_orgs_in_vietnam_or_zones(X).
% r1299 BLLD_45-2019.D150.K2 (compiled)
must_comply_with_vietnamese_law(X) :- vietnamese_citizen(X), work_for_foreign_individual_in_vietnam(X).
% r1300 BLLD_45-2019.D150.K2 (compiled)
may_protected_by_law(X) :- vietnamese_citizen(X), work_for_foreign_orgs_in_vietnam_or_zones(X).
% r1301 BLLD_45-2019.D150.K2 (compiled)
may_protected_by_law(X) :- vietnamese_citizen(X), work_for_foreign_individual_in_vietnam(X).
% r1302 BLLD_45-2019.D151.K1 (compiled_children_and)
foreign_worker(X) :- work(X), in_vietnam(X), have_foreign_nationality(X), aged_18_or_older(X), have_full_civil_act_capacity(X), have_qualifications_or_experience(X), have_adequate_health_per_minister_of_health(X), -serving_penalty(X), have_work_permit_issued_by_competent_authority(X).
% r1303 BLLD_45-2019.D151.K1 (compiled)
must_meet_conditions(X) :- foreign_worker(X).
% r1304 BLLD_45-2019.D151.K2 (compiled)
forbidden_exceed_work_permit_term(X) :- contract_term_for_foreign_worker_in_vietnam(X).
% r1305 BLLD_45-2019.D151.K2 (compiled)
may_agree_to_conclude_multiple_definite_term_contracts(X) :- both_parties(X), employ_foreign_worker_in_vietnam(X).
% r1306 BLLD_45-2019.D151.K3 (compiled)
must_comply_with_vietnamese_labor_law(X) :- foreign_worker(X), work(X), in_vietnam(X), not international_treaty_has_other_provisions(X).
% r1307 BLLD_45-2019.D151.K3 (compiled)
may_protected_by_vietnamese_law(X) :- foreign_worker(X), work(X), in_vietnam(X), not international_treaty_has_other_provisions(X).
% r1308 BLLD_45-2019.D152.K1 (compiled)
may_recruit_foreign_worker_for_management_position(X) :- enterprise_agency_org_individual_contractor(X), -meet_requirements(X), according_to_production_and_business_needs(X).
% r1309 BLLD_45-2019.D152.K1 (compiled)
may_recruit_foreign_worker_for_executive_position(X) :- enterprise_agency_org_individual_contractor(X), -meet_requirements(X), according_to_production_and_business_needs(X).
% r1310 BLLD_45-2019.D152.K1 (compiled)
may_recruit_foreign_worker_for_expert_position(X) :- enterprise_agency_org_individual_contractor(X), -meet_requirements(X), according_to_production_and_business_needs(X).
% r1311 BLLD_45-2019.D152.K1 (compiled)
may_recruit_foreign_worker_for_technical_position(X) :- enterprise_agency_org_individual_contractor(X), -meet_requirements(X), according_to_production_and_business_needs(X).
% r1312 BLLD_45-2019.D152.K2 (compiled)
must_explain_labor_demand(X) :- enterprise_agency_organization_individual(X), recruit_foreign_worker_in_vietnam(X).
% r1313 BLLD_45-2019.D152.K2 (compiled)
must_obtain_written_approval_of_competent_state_agency(X) :- enterprise_agency_organization_individual(X), recruit_foreign_worker_in_vietnam(X).
% r1314 BLLD_45-2019.D152.K3 (compiled)
must_declare_foreign_labor_needs_for_bidding_package(X) :- contractor(X), recruit_foreign_worker_in_vietnam(X), employ_foreign_worker_in_vietnam(X).
% r1315 BLLD_45-2019.D152.K3 (compiled)
must_obtain_written_approval_of_competent_state_agency(X) :- contractor(X), recruit_foreign_worker_in_vietnam(X), employ_foreign_worker_in_vietnam(X).
% r1316 BLLD_45-2019.D153.K1 (compiled)
must_present_work_permit(X) :- foreign_worker(X), requested_by_competent_state_agency(X).
% r1317 BLLD_45-2019.D153.K2 (compiled)
compelled_to_exit(X) :- foreign_worker(X), work(X), in_vietnam(X), -have_work_permit(X), under_foreigners_entry_exit_residence_law(X).
% r1318 BLLD_45-2019.D153.K2 (compiled)
expelled(X) :- foreign_worker(X), work(X), in_vietnam(X), -have_work_permit(X), under_foreigners_entry_exit_residence_law(X).
% r1319 BLLD_45-2019.D153.K3 (compiled)
must_handled(X) :- employer(X), employ_foreign_worker_to_work_for_oneself(X), -have_work_permit(X), under_provisions_of_law(X).
% r1320 BLLD_45-2019.D154.K1 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), owner_or_member_of_llc_with_prescribed_capital(X).
% r1321 BLLD_45-2019.D154.K3 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), head_of_representative_office_or_project(X).
% r1322 BLLD_45-2019.D154.K3 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), mainly_responsible_for_intl_org_or_foreign_ngo(X).
% r1323 BLLD_45-2019.D154.K4 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), enter_vietnam_for_under_3_months(X), offer_services(X).
% r1324 BLLD_45-2019.D154.K5 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), enter_vietnam_for_under_3_months(X), handle_complex_tech_incident_unhandled_in_vietnam(X).
% r1325 BLLD_45-2019.D154.K6 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), foreign_lawyer_licensed_to_practice_in_vietnam(X).
% r1326 BLLD_45-2019.D154.K7 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), case_under_treaty_to_which_vietnam_is_member(X).
% r1327 BLLD_45-2019.D154.K8 (compiled)
not_applicable_issue_work_permit(X) :- foreign_worker_in_vietnam(X), marry_vietnamese_citizen(X), reside(X), in_vietnam(X).
% r1329 BLLD_45-2019.D155 (compiled)
may_extend_only_once_up_to_2_years(X) :- extend_work_permit(X).
% r1330 BLLD_45-2019.D156.K1 (compiled)
work_permit_ceases_to_be_effective(X) :- work_permit_term_expires(X).
% r1331 BLLD_45-2019.D156.K2 (compiled)
work_permit_ceases_to_be_effective(X) :- terminate_employment_contract(X).
% r1332 BLLD_45-2019.D156.K3 (compiled)
work_permit_ceases_to_be_effective(X) :- -contract_contents_match_work_permit(X).
% r1333 BLLD_45-2019.D156.K4 (compiled)
work_permit_ceases_to_be_effective(X) :- -work_according_to_work_permit_contents(X).
% r1334 BLLD_45-2019.D156.K5 (compiled)
work_permit_ceases_to_be_effective(X) :- time_limit_expires(X).
% r1335 BLLD_45-2019.D156.K5 (compiled)
work_permit_ceases_to_be_effective(X) :- terminate(X).
% r1336 BLLD_45-2019.D156.K6 (compiled)
work_permit_ceases_to_be_effective(X) :- foreign_notice_ceasing_worker_assignment(X).
% r1337 BLLD_45-2019.D156.K7 (compiled)
work_permit_ceases_to_be_effective(X) :- employ_foreign_worker(X), cease_operations(X).
% r1338 BLLD_45-2019.D156.K8 (compiled)
work_permit_ceases_to_be_effective(X) :- revoke_work_permit(X).
% r1339 BLLD_45-2019.D159.K1 (compiled)
must_ensure_working_conditions(X) :- employer(X).
% r1340 BLLD_45-2019.D159.K1 (compiled)
must_ensure_work_tools(X) :- employer(X).
% r1341 BLLD_45-2019.D159.K1 (compiled)
must_ensure_occupational_safety_and_health(X) :- employer(X).
% r1342 BLLD_45-2019.D159.K1 (compiled)
must_organize_periodic_health_checks_for_disabled(X) :- employer(X).
% r1343 BLLD_45-2019.D159.K2 (compiled)
must_consult_disabled_employees(X) :- employer(X), decide_matters_on_disabled_rights_and_interests(X).
% r1344 BLLD_45-2019.D160.K1 (compiled)
forbidden_employ_disabled_51_percent_or_severe_overtime(X) :- not consent(X).
% r1345 BLLD_45-2019.D160.K1 (compiled)
forbidden_employ_disabled_51_percent_or_severe_at_night(X) :- not consent(X).
% r1346 BLLD_45-2019.D160.K2 (compiled)
forbidden_employ_disabled_in_heavy_hazardous_work(X) :- -consent(X), provide_full_info_on_job(X).
% r1347 BLLD_45-2019.D161.K1 (compiled)
domestic_worker(X) :- employee(X), regularly_perform_household_work(X).
% r1348 BLLD_45-2019.D161.K1 (compiled)
include_housework(X) :- household_work(X), -related_to_commercial_activities(X).
% r1349 BLLD_45-2019.D161.K1 (compiled)
include_home_management(X) :- household_work(X), -related_to_commercial_activities(X).
% r1350 BLLD_45-2019.D161.K1 (compiled)
include_childcare(X) :- household_work(X), -related_to_commercial_activities(X).
% r1351 BLLD_45-2019.D161.K1 (compiled)
include_patient_care(X) :- household_work(X), -related_to_commercial_activities(X).
% r1352 BLLD_45-2019.D161.K1 (compiled)
include_elderly_care(X) :- household_work(X), -related_to_commercial_activities(X).
% r1353 BLLD_45-2019.D161.K1 (compiled)
include_driving(X) :- household_work(X), -related_to_commercial_activities(X).
% r1354 BLLD_45-2019.D161.K1 (compiled)
include_gardening(X) :- household_work(X), -related_to_commercial_activities(X).
% r1355 BLLD_45-2019.D161.K1 (compiled)
include_other_work_for_household(X) :- household_work(X), -related_to_commercial_activities(X).
% r1356 BLLD_45-2019.D162.K1 (compiled)
must_enter_into_written_employment_contract(X) :- employer(X).
% r1357 BLLD_45-2019.D162.K2 (compiled)
agree_on_domestic_worker_contract_term(X) :- both_parties(X).
% r1358 BLLD_45-2019.D162.K2 (compiled)
may_unilaterally_terminate_contract_at_any_time(X) :- one_party(X).
% r1359 BLLD_45-2019.D162.K2 (compiled)
must_notify_at_least_15_days_in_advance(X) :- one_party(X).
% r1360 BLLD_45-2019.D162.K3 (compiled)
agree_on_wage_payment_form(X) :- both_parties(X), in_employment_contract(X).
% r1361 BLLD_45-2019.D162.K3 (compiled)
agree_on_wage_payment_period(X) :- both_parties(X), in_employment_contract(X).
% r1362 BLLD_45-2019.D162.K3 (compiled)
agree_on_daily_working_hours(X) :- both_parties(X), in_employment_contract(X).
% r1363 BLLD_45-2019.D162.K3 (compiled)
agree_on_accommodation(X) :- both_parties(X), in_employment_contract(X).
% r1364 BLLD_45-2019.D163.K1 (compiled)
must_fully_implement_contractual_agreements(X) :- employer(X).
% r1365 BLLD_45-2019.D163.K2 (compiled)
must_pay_social_and_health_insurance_amount(X) :- employer(X).
% r1366 BLLD_45-2019.D163.K2 (compiled)
proactively_join_social_health_insurance(X) :- employee(X).
% r1367 BLLD_45-2019.D163.K3 (compiled)
must_respect_honor_and_dignity(X) :- employer(X).
% r1368 BLLD_45-2019.D163.K4 (compiled)
must_arrange_hygienic_food_and_accommodation(X) :- employer(X), have_agreement(X).
% r1369 BLLD_45-2019.D163.K5 (compiled)
must_create_opportunity_for_education_and_training(X) :- employer(X).
% r1370 BLLD_45-2019.D163.K6 (compiled)
must_pay_travel_expenses(X) :- employer(X), cease_employment_and_return_to_residence(X), not terminate_employment_contract_before_term(X).
% r1371 BLLD_45-2019.D164.K1 (compiled)
must_fully_implement_contractual_agreements(X) :- domestic_worker(X).
% r1372 BLLD_45-2019.D164.K2 (compiled)
must_compensate(X) :- domestic_worker(X), under_agreement(X), damage_employer_assets(X).
% r1373 BLLD_45-2019.D164.K2 (compiled)
must_compensate(X) :- domestic_worker(X), under_agreement(X), lose_employer_assets(X).
% r1374 BLLD_45-2019.D164.K2 (compiled)
must_compensate(X) :- domestic_worker(X), under_provisions_of_law(X), damage_employer_assets(X).
% r1375 BLLD_45-2019.D164.K2 (compiled)
must_compensate(X) :- domestic_worker(X), under_provisions_of_law(X), lose_employer_assets(X).
% r1376 BLLD_45-2019.D164.K3 (compiled)
must_promptly_notify_accident_and_safety_risks(X) :- domestic_worker(X).
% r1377 BLLD_45-2019.D164.K4 (compiled)
must_denounce_to_competent_authority(X) :- domestic_worker(X), mistreat_employee(X).
% r1378 BLLD_45-2019.D164.K4 (compiled)
must_denounce_to_competent_authority(X) :- domestic_worker(X), commit_sexual_harassment(X).
% r1379 BLLD_45-2019.D164.K4 (compiled)
must_denounce_to_competent_authority(X) :- domestic_worker(X), commit_forced_labor(X).
% r1380 BLLD_45-2019.D164.K4 (compiled)
must_denounce_to_competent_authority(X) :- domestic_worker(X), commit_other_illegal_act(X).
% r1381 BLLD_45-2019.D165.K1 (compiled)
forbidden_mistreat(X) :- employer(X).
% r1382 BLLD_45-2019.D165.K1 (compiled)
forbidden_sexual_harassment(X) :- employer(X).
% r1383 BLLD_45-2019.D165.K1 (compiled)
forbidden_forced_labor(X) :- employer(X).
% r1384 BLLD_45-2019.D165.K1 (compiled)
forbidden_use_force(X) :- employer(X).
% r1385 BLLD_45-2019.D165.K2 (compiled)
forbidden_assign_work_outside_employment_contract(X) :- employer(X).
% r1386 BLLD_45-2019.D165.K3 (compiled)
forbidden_retain_identity_documents(X) :- employer(X).
% r1387 BLLD_45-2019.D166 (compiled)
may_apply_suitable_training_and_skill_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_art_field(X).
% r1388 BLLD_45-2019.D166 (compiled)
may_apply_suitable_training_and_skill_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_physical_training_and_sports_field(X).
% r1389 BLLD_45-2019.D166 (compiled)
may_apply_suitable_training_and_skill_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_maritime_field(X).
% r1390 BLLD_45-2019.D166 (compiled)
may_apply_suitable_training_and_skill_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_aviation_field(X).
% r1391 BLLD_45-2019.D166 (compiled)
may_apply_suitable_employment_contract_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_art_field(X).
% r1392 BLLD_45-2019.D166 (compiled)
may_apply_suitable_employment_contract_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_physical_training_and_sports_field(X).
% r1393 BLLD_45-2019.D166 (compiled)
may_apply_suitable_employment_contract_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_maritime_field(X).
% r1394 BLLD_45-2019.D166 (compiled)
may_apply_suitable_employment_contract_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_aviation_field(X).
% r1395 BLLD_45-2019.D166 (compiled)
may_apply_suitable_wage_and_bonus_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_art_field(X).
% r1396 BLLD_45-2019.D166 (compiled)
may_apply_suitable_wage_and_bonus_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_physical_training_and_sports_field(X).
% r1397 BLLD_45-2019.D166 (compiled)
may_apply_suitable_wage_and_bonus_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_maritime_field(X).
% r1398 BLLD_45-2019.D166 (compiled)
may_apply_suitable_wage_and_bonus_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_aviation_field(X).
% r1399 BLLD_45-2019.D166 (compiled)
may_apply_suitable_working_and_rest_time_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_art_field(X).
% r1400 BLLD_45-2019.D166 (compiled)
may_apply_suitable_working_and_rest_time_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_physical_training_and_sports_field(X).
% r1401 BLLD_45-2019.D166 (compiled)
may_apply_suitable_working_and_rest_time_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_maritime_field(X).
% r1402 BLLD_45-2019.D166 (compiled)
may_apply_suitable_working_and_rest_time_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_aviation_field(X).
% r1403 BLLD_45-2019.D166 (compiled)
may_apply_suitable_osh_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_art_field(X).
% r1404 BLLD_45-2019.D166 (compiled)
may_apply_suitable_osh_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_physical_training_and_sports_field(X).
% r1405 BLLD_45-2019.D166 (compiled)
may_apply_suitable_osh_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_maritime_field(X).
% r1406 BLLD_45-2019.D166 (compiled)
may_apply_suitable_osh_regimes(X) :- employee(X), as_prescribed_by_government(X), work_in_aviation_field(X).
% r1407 BLLD_45-2019.D167 (compiled)
may_agree_with_employer(X) :- employee(X).
% r1408 BLLD_45-2019.D167 (compiled)
may_take_work_to_do_at_home(X) :- employee(X).
% r1409 BLLD_45-2019.D168.K1 (compiled)
must_join_compulsory_social_insurance(X) :- employer_and_employee(X).
% r1410 BLLD_45-2019.D168.K1 (compiled)
must_join_health_insurance(X) :- employer_and_employee(X).
% r1411 BLLD_45-2019.D168.K1 (compiled)
must_join_unemployment_insurance(X) :- employer_and_employee(X).
% r1412 BLLD_45-2019.D168.K1 (compiled)
may_receive_insurance_benefits_under_law(X) :- employee(X).
% r1413 BLLD_45-2019.D168.K1 (compiled)
encourage_joining_other_insurance_forms(X) :- employer_and_employee(X).
% r1414 BLLD_45-2019.D168.K2 (compiled)
may_neg_pay_wage(X) :- employer(X), take_leave_with_social_insurance_benefits(X), not have_other_agreement(X).
% r1415 BLLD_45-2019.D168.K3 (compiled)
must_pay_equivalent_insurance_amount(X) :- employer(X), -subject_to_compulsory_social_insurance(X).
% r1416 BLLD_45-2019.D168.K3 (compiled)
must_pay_equivalent_insurance_amount(X) :- employer(X), -subject_to_health_insurance(X).
% r1417 BLLD_45-2019.D168.K3 (compiled)
must_pay_equivalent_insurance_amount(X) :- employer(X), -subject_to_unemployment_insurance(X).
% r1418 BLLD_45-2019.D169.K1 (compiled)
may_receive_pension(X) :- employee(X), satisfy_social_insurance_contribution_duration(X), reach_retirement_age(X).
% r1419 BLLD_45-2019.D169.K2 (compiled)
retirement_age_adjusted_on_roadmap(X) :- employee(X), under_normal_working_conditions(X).
% r1420 BLLD_45-2019.D169.K2 (compiled)
retirement_age_60_3m_male_55_4m_female(X) :- employee(X), from_2021(X), under_normal_working_conditions(X).
% r1421 BLLD_45-2019.D169.K2 (compiled)
increase_3_months_male_4_months_female_yearly(X) :- employee(X), under_normal_working_conditions(X).
% r1422 BLLD_45-2019.D169.K3 (compiled)
may_retire_at_lower_age(X) :- employee(X), suffer_working_capacity_reduction(X), not law_has_other_provisions(X).
% r1423 BLLD_45-2019.D169.K3 (compiled)
may_retire_at_lower_age(X) :- employee(X), do_particularly_heavy_hazardous_dangerous_work(X), not law_has_other_provisions(X).
% r1424 BLLD_45-2019.D169.K3 (compiled)
may_retire_at_lower_age(X) :- employee(X), do_heavy_hazardous_dangerous_work(X), not law_has_other_provisions(X).
% r1425 BLLD_45-2019.D169.K3 (compiled)
may_retire_at_lower_age(X) :- employee(X), work_in_extremely_difficult_socio_economic_area(X), not law_has_other_provisions(X).
% r1426 BLLD_45-2019.D169.K3 (compiled)
up_to_5_years_lower_than_prescribed_age(X) :- employee(X), suffer_working_capacity_reduction(X), not law_has_other_provisions(X).
% r1427 BLLD_45-2019.D169.K3 (compiled)
up_to_5_years_lower_than_prescribed_age(X) :- employee(X), do_particularly_heavy_hazardous_dangerous_work(X), not law_has_other_provisions(X).
% r1428 BLLD_45-2019.D169.K3 (compiled)
up_to_5_years_lower_than_prescribed_age(X) :- employee(X), do_heavy_hazardous_dangerous_work(X), not law_has_other_provisions(X).
% r1429 BLLD_45-2019.D169.K3 (compiled)
up_to_5_years_lower_than_prescribed_age(X) :- employee(X), work_in_extremely_difficult_socio_economic_area(X), not law_has_other_provisions(X).
% r1430 BLLD_45-2019.D169.K4 (compiled)
may_retire_at_higher_age(X) :- employee(X), have_high_technical_professional_qualifications(X), not have_other_provisions(X).
% r1431 BLLD_45-2019.D169.K4 (compiled)
may_retire_at_higher_age(X) :- employee(X), some_special_cases(X), not have_other_provisions(X).
% r1432 BLLD_45-2019.D169.K4 (compiled)
up_to_5_years_higher_than_prescribed_age(X) :- employee(X), have_high_technical_professional_qualifications(X), not have_other_provisions(X).
% r1433 BLLD_45-2019.D169.K4 (compiled)
up_to_5_years_higher_than_prescribed_age(X) :- employee(X), some_special_cases(X), not have_other_provisions(X).
% r1434 BLLD_45-2019.D170.K1 (compiled)
may_establish_trade_union(X) :- employee(X), under_provisions_of_trade_union_law(X).
% r1435 BLLD_45-2019.D170.K1 (compiled)
may_join_trade_union(X) :- employee(X), under_provisions_of_trade_union_law(X).
% r1436 BLLD_45-2019.D170.K1 (compiled)
may_operate_in_trade_union(X) :- employee(X), under_provisions_of_trade_union_law(X).
% r1437 BLLD_45-2019.D170.K2 (compiled)
may_establish_employee_representative_organization(X) :- enterprise_employee(X).
% r1438 BLLD_45-2019.D170.K2 (compiled)
may_join_employee_representative_organization(X) :- enterprise_employee(X).
% r1439 BLLD_45-2019.D170.K2 (compiled)
may_operate_in_employees_organization_at_enterprise(X) :- enterprise_employee(X).
% r1440 BLLD_45-2019.D170.K3 (compiled)
equal_in_representing_and_protecting_employees(X) :- employee_representative_organization(X), applies_d170_k1(X).
% r1441 BLLD_45-2019.D170.K3 (compiled)
equal_in_representing_and_protecting_employees(X) :- employee_representative_organization(X), applies_d170_k2(X).
% r1442 BLLD_45-2019.D171.K1 (compiled)
established(X) :- grassroots_trade_union(X), belong_to_vietnam_trade_union_system(X), at_agencies(X).
% r1443 BLLD_45-2019.D171.K1 (compiled)
established(X) :- grassroots_trade_union(X), belong_to_vietnam_trade_union_system(X), at_organizations(X).
% r1444 BLLD_45-2019.D171.K1 (compiled)
established(X) :- grassroots_trade_union(X), belong_to_vietnam_trade_union_system(X), at_units(X).
% r1445 BLLD_45-2019.D171.K1 (compiled)
established(X) :- grassroots_trade_union(X), belong_to_vietnam_trade_union_system(X), at_enterprises(X).
% r1446 BLLD_45-2019.D172.K1 (compiled)
established(X) :- employees_organization_at_enterprise(X), grant_registration(X).
% r1447 BLLD_45-2019.D172.K1 (compiled)
operate_lawfully(X) :- employees_organization_at_enterprise(X), grant_registration(X).
% r1448 BLLD_45-2019.D172.K1 (compiled)
must_organize_complying_with_constitution_law_charter(X) :- employees_organization_at_enterprise(X).
% r1449 BLLD_45-2019.D172.K1 (compiled)
must_organize_ensuring_voluntariness(X) :- employees_organization_at_enterprise(X).
% r1450 BLLD_45-2019.D172.K1 (compiled)
must_organize_ensuring_self_governance(X) :- employees_organization_at_enterprise(X).
% r1451 BLLD_45-2019.D172.K1 (compiled)
must_organize_ensuring_democracy(X) :- employees_organization_at_enterprise(X).
% r1452 BLLD_45-2019.D172.K1 (compiled)
must_organize_ensuring_transparency(X) :- employees_organization_at_enterprise(X).
% r1453 BLLD_45-2019.D172.K1 (compiled)
must_operate_complying_with_constitution_law_charter(X) :- employees_organization_at_enterprise(X).
% r1454 BLLD_45-2019.D172.K1 (compiled)
must_operate_ensuring_voluntariness(X) :- employees_organization_at_enterprise(X).
% r1455 BLLD_45-2019.D172.K1 (compiled)
must_operate_ensuring_self_governance(X) :- employees_organization_at_enterprise(X).
% r1456 BLLD_45-2019.D172.K1 (compiled)
must_operate_ensuring_democracy(X) :- employees_organization_at_enterprise(X).
% r1457 BLLD_45-2019.D172.K1 (compiled)
must_operate_ensuring_transparency(X) :- employees_organization_at_enterprise(X).
% r1458 BLLD_45-2019.D172.K2 (compiled)
revoke_registration(X) :- employees_organization_at_enterprise(X), violate_organization_principles_and_purposes(X), applies_d174_k1_b(X).
% r1459 BLLD_45-2019.D172.K2 (compiled)
cease_to_exist(X) :- employees_organization_at_enterprise(X), divide_separate_consolidate_merge_dissolve(X).
% r1460 BLLD_45-2019.D172.K2 (compiled)
cease_to_exist(X) :- employees_organization_at_enterprise(X), dissolve_or_bankrupt(X).
% r1461 BLLD_45-2019.D172.K3 (compiled)
implemented(X) :- employees_organization_at_enterprise(X), join_vietnam_trade_union(X), under_provisions_of_trade_union_law(X).
% r1462 BLLD_45-2019.D173.K1 (compiled)
must_have_minimum_number_of_members_in_enterprise(X) :- employees_organization_at_enterprise(X), at_time_of_registration(X).
% r1463 BLLD_45-2019.D173.K2 (compiled)
elect(X) :- member_of_employees_organization_at_enterprise(X).
% r1464 BLLD_45-2019.D173.K2 (compiled)
leadership_board_member(X) :- vietnamese_worker(X), work_at_enterprise(X), -under_criminal_prosecution(X), -serving_penalty(X), -have_criminal_record_expunged(X), commit_crimes_against_national_security(X).
% r1465 BLLD_45-2019.D173.K2 (compiled)
leadership_board_member(X) :- vietnamese_worker(X), work_at_enterprise(X), -under_criminal_prosecution(X), -serving_penalty(X), -have_criminal_record_expunged(X), commit_crimes_against_human_and_citizen_rights(X).
% r1466 BLLD_45-2019.D173.K2 (compiled)
leadership_board_member(X) :- vietnamese_worker(X), work_at_enterprise(X), -under_criminal_prosecution(X), -serving_penalty(X), -have_criminal_record_expunged(X), commit_crimes_against_property(X).
% r1468 BLLD_45-2019.D174.K1 (compiled)
must_merge_organization(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1469 BLLD_45-2019.D174.K1 (compiled)
must_rename_organization(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1470 BLLD_45-2019.D174.K1 (compiled)
must_dissolve_organization(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1471 BLLD_45-2019.D174.K1 (compiled)
must_affiliate_organization(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1472 BLLD_45-2019.D174.K1 (compiled)
must_join_vietnam_trade_union(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1473 BLLD_45-2019.D174.K1 (compiled)
must_monitor(X) :- finances_of_employees_organization_at_enterprise(X).
% r1474 BLLD_45-2019.D174.K1 (compiled)
must_store(X) :- finances_of_employees_organization_at_enterprise(X).
% r1475 BLLD_45-2019.D174.K1 (compiled)
must_publicly_disclose_to_members(X) :- finances_of_employees_organization_at_enterprise(X), annually(X).
% r1476 BLLD_45-2019.D174.K1 (compiled)
must_adopt_organization_charter(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1477 BLLD_45-2019.D174.K1 (compiled)
must_amend_organization_charter(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1478 BLLD_45-2019.D174.K1 (compiled)
must_supplement_organization_charter(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1479 BLLD_45-2019.D174.K1 (compiled)
must_elect_head_and_leadership_board_members(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1480 BLLD_45-2019.D174.K1 (compiled)
must_dismiss_head_and_leadership_board_members(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1481 BLLD_45-2019.D174.K1 (compiled)
must_divide_organization(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1482 BLLD_45-2019.D174.K1 (compiled)
must_separate_organization(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1483 BLLD_45-2019.D174.K1 (compiled)
must_consolidate_organization(X) :- member_of_employees_organization_at_enterprise(X), by_majority(X).
% r1484 BLLD_45-2019.D174.K1.a (compiled)
must_name_and_address_of_organization(X) :- charter_of_employees_organization_at_enterprise(X).
% r1485 BLLD_45-2019.D174.K1.a (compiled)
must_emblem(X) :- charter_of_employees_organization_at_enterprise(X), exists(X).
% r1486 BLLD_45-2019.D174.K1.b (compiled)
must_aim_to_protect_members_lawful_rights(X) :- charter_of_employees_organization_at_enterprise(X).
% r1487 BLLD_45-2019.D174.K1.b (compiled)
must_aim_to_settle_issues_with_employer(X) :- charter_of_employees_organization_at_enterprise(X).
% r1488 BLLD_45-2019.D174.K1.b (compiled)
must_aim_to_build_harmonious_labor_relations(X) :- charter_of_employees_organization_at_enterprise(X).
% r1489 BLLD_45-2019.D174.K1.c (compiled)
must_conditions_and_procedures_to_join_and_leave(X) :- charter_of_employees_organization_at_enterprise(X).
% r1490 BLLD_45-2019.D174.K1.d (compiled)
must_organizational_structure_term_and_representative(X) :- charter_of_employees_organization_at_enterprise(X).
% r1491 BLLD_45-2019.D174.K1.dd (compiled)
must_principles_of_organization_and_operation(X) :- charter_of_employees_organization_at_enterprise(X).
% r1492 BLLD_45-2019.D174.K1.e (compiled)
must_procedures_for_adopting_organization_decisions(X) :- charter_of_employees_organization_at_enterprise(X).
% r1493 BLLD_45-2019.D174.K1.g (compiled)
must_membership_dues_assets_finances_and_management(X) :- charter_of_employees_organization_at_enterprise(X).
% r1494 BLLD_45-2019.D174.K1.h (compiled)
must_make_member_petitions_within_organization(X) :- charter_of_employees_organization_at_enterprise(X).
% r1495 BLLD_45-2019.D174.K1.h (compiled)
must_resolve_member_petitions_within_organization(X) :- charter_of_employees_organization_at_enterprise(X).
% r1496 BLLD_45-2019.D175.K1.a (compiled)
forbidden_require_joining_grassroots_employee_rep_org(X) :- employer(X).
% r1497 BLLD_45-2019.D175.K1.a (compiled)
forbidden_neg_join_grassroots_employee_rep_org(X) :- employer(X).
% r1498 BLLD_45-2019.D175.K1.a (compiled)
forbidden_leave_grassroots_employee_rep_org(X) :- employer(X).
% r1499 BLLD_45-2019.D175.K1.a (compiled)
recruit(X) :- employee(X).
% r1500 BLLD_45-2019.D175.K1.a (compiled)
conclude_employment_contract(X) :- employee(X).
% r1501 BLLD_45-2019.D175.K1.a (compiled)
extend_employment_contract(X) :- employee(X).
% r1502 BLLD_45-2019.D175.K1.b (compiled)
forbidden_dismiss_employee(X) :- employer(X).
% r1503 BLLD_45-2019.D175.K1.b (compiled)
forbidden_handle_labor_discipline_violation(X) :- employer(X).
% r1504 BLLD_45-2019.D175.K1.b (compiled)
forbidden_unilaterally_terminate_employment_contract(X) :- employer(X).
% r1505 BLLD_45-2019.D175.K1.b (compiled)
forbidden_neg_continue_entering_into_employment_contract(X) :- employer(X).
% r1506 BLLD_45-2019.D175.K1.b (compiled)
forbidden_neg_continue_extending_employment_contract(X) :- employer(X).
% r1507 BLLD_45-2019.D175.K1.b (compiled)
forbidden_transfer_to_other_work(X) :- employer(X).
% r1508 BLLD_45-2019.D175.K1.c (compiled)
forbidden_discriminate_in_wage(X) :- employer(X).
% r1509 BLLD_45-2019.D175.K1.c (compiled)
forbidden_discriminate_in_working_hours(X) :- employer(X).
% r1510 BLLD_45-2019.D175.K1.c (compiled)
forbidden_discriminate_in_other_rights_and_obligations(X) :- employer(X).
% r1511 BLLD_45-2019.D175.K1.d (compiled)
forbidden_obstruct(X) :- employer(X).
% r1512 BLLD_45-2019.D175.K1.d (compiled)
forbidden_cause_work_related_difficulties(X) :- employer(X).
% r1513 BLLD_45-2019.D175.K1.d (compiled)
forbidden_weaken_activities_of_grassroots_rep_org(X) :- employer(X).
% r1514 BLLD_45-2019.D175.K2 (compiled)
forbidden_interfere_with_grassroots_employee_rep_org(X) :- employer(X).
% r1515 BLLD_45-2019.D175.K2 (compiled)
forbidden_manipulate_grassroots_employee_rep_org(X) :- employer(X).
% r1516 BLLD_45-2019.D176.K1.a (compiled)
may_access_employees(X) :- grassroots_employee_rep_org_board_member(X), at_workplace(X), perform_grassroots_rep_org_tasks(X).
% r1517 BLLD_45-2019.D176.K1.a (compiled)
must_ensure_employers_normal_operations(X) :- exercise_of_this_right(X).
% r1518 BLLD_45-2019.D176.K1.b (compiled)
may_access_employer(X) :- grassroots_employee_rep_org_board_member(X).
% r1519 BLLD_45-2019.D176.K1.b (compiled)
may_perform_representation_tasks_of_rep_org(X) :- grassroots_employee_rep_org_board_member(X).
% r1520 BLLD_45-2019.D176.K1.c (compiled)
may_use_working_hours(X) :- grassroots_employee_rep_org_board_member(X).
% r1521 BLLD_45-2019.D176.K1.c (compiled)
may_perform_grassroots_rep_org_work(X) :- grassroots_employee_rep_org_board_member(X).
% r1522 BLLD_45-2019.D176.K1.c (compiled)
may_receive_wage(X) :- grassroots_employee_rep_org_board_member(X).
% r1523 BLLD_45-2019.D176.K1.d (compiled)
may_enjoy_other_safeguards_in_labor_relations(X) :- grassroots_employee_rep_org_board_member(X), under_provisions_of_law(X).
% r1524 BLLD_45-2019.D176.K3 (compiled)
may_agree_on_additional_time_beyond_minimum(X) :- grassroots_employee_rep_org_and_employer(X).
% r1525 BLLD_45-2019.D176.K3 (compiled)
may_agree_on_rep_org_leaders_working_time_usage(X) :- grassroots_employee_rep_org_and_employer(X).
% r1526 BLLD_45-2019.D177.K1 (compiled)
forbidden_obstruct(X) :- employer(X), conduct_lawful_activities(X).
% r1527 BLLD_45-2019.D177.K1 (compiled)
forbidden_cause_difficulties(X) :- employer(X), conduct_lawful_activities(X).
% r1528 BLLD_45-2019.D177.K1 (compiled)
establish_employee_representative_organization(X) :- employee(X), conduct_lawful_activities(X).
% r1529 BLLD_45-2019.D177.K1 (compiled)
join_employee_representative_organization(X) :- employee(X), conduct_lawful_activities(X).
% r1530 BLLD_45-2019.D177.K1 (compiled)
participate_in_grassroots_rep_org_activities(X) :- employee(X), conduct_lawful_activities(X).
% r1531 BLLD_45-2019.D177.K2 (compiled)
must_recognize_rights_of_lawful_grassroots_rep_org(X) :- employer(X).
% r1532 BLLD_45-2019.D177.K2 (compiled)
must_respect_rights_of_lawful_grassroots_rep_org(X) :- employer(X).
% r1533 BLLD_45-2019.D177.K3 (compiled)
must_agree_in_writing_with_grassroots_rep_org_board(X) :- employer(X), unilaterally_terminate_rep_org_board_member(X).
% r1534 BLLD_45-2019.D177.K3 (compiled)
must_agree_in_writing_with_grassroots_rep_org_board(X) :- employer(X), transfer_rep_org_board_member_to_other_work(X).
% r1535 BLLD_45-2019.D177.K3 (compiled)
must_agree_in_writing_with_grassroots_rep_org_board(X) :- employer(X), dismiss_rep_org_board_member(X).
% r1536 BLLD_45-2019.D177.K3 (compiled)
must_report_to_provincial_labor_agency(X) :- both_parties(X), -reach_agreement(X).
% r1537 BLLD_45-2019.D177.K3 (compiled)
may_decide(X) :- employer(X), after_30_days_from_report_to_provincial_agency(X).
% r1538 BLLD_45-2019.D177.K3 (compiled)
may_request_labor_dispute_settlement(X) :- employee_or_grassroots_rep_org_board(X), -agree_with_employers_decision(X), under_legally_prescribed_procedures(X).
% r1539 BLLD_45-2019.D177.K4 (compiled)
must_extend_rep_org_board_member_contract_to_term_end(X) :- employer(X).
% r1540 BLLD_45-2019.D178.K1 (compiled)
may_collective_bargaining(X) :- grassroots_employee_representative_organization(X).
% r1541 BLLD_45-2019.D178.K2 (compiled)
may_conduct_dialogue(X) :- grassroots_employee_representative_organization(X), at_workplace(X).
% r1542 BLLD_45-2019.D178.K3 (compiled)
may_consult_on_developing_wage_scales(X) :- grassroots_employee_representative_organization(X).
% r1543 BLLD_45-2019.D178.K3 (compiled)
may_consult_on_developing_wage_tables(X) :- grassroots_employee_representative_organization(X).
% r1544 BLLD_45-2019.D178.K3 (compiled)
may_consult_on_developing_labor_norms(X) :- grassroots_employee_representative_organization(X).
% r1545 BLLD_45-2019.D178.K3 (compiled)
may_consult_on_developing_wage_payment_regulations(X) :- grassroots_employee_representative_organization(X).
% r1546 BLLD_45-2019.D178.K3 (compiled)
may_consult_on_developing_bonus_regulations(X) :- grassroots_employee_representative_organization(X).
% r1547 BLLD_45-2019.D178.K3 (compiled)
may_consult_on_developing_internal_labor_regulations(X) :- grassroots_employee_representative_organization(X).
% r1548 BLLD_45-2019.D178.K3 (compiled)
may_consult_on_developing_member_rights_matters(X) :- grassroots_employee_representative_organization(X).
% r1549 BLLD_45-2019.D178.K3 (compiled)
may_supervise_implementing_wage_scales(X) :- grassroots_employee_representative_organization(X).
% r1550 BLLD_45-2019.D178.K3 (compiled)
may_supervise_implementing_wage_tables(X) :- grassroots_employee_representative_organization(X).
% r1551 BLLD_45-2019.D178.K3 (compiled)
may_supervise_implementing_labor_norms(X) :- grassroots_employee_representative_organization(X).
% r1552 BLLD_45-2019.D178.K3 (compiled)
may_supervise_implementing_wage_payment_regulations(X) :- grassroots_employee_representative_organization(X).
% r1553 BLLD_45-2019.D178.K3 (compiled)
may_supervise_implementing_bonus_regulations(X) :- grassroots_employee_representative_organization(X).
% r1554 BLLD_45-2019.D178.K3 (compiled)
may_supervise_implementing_internal_labor_regulations(X) :- grassroots_employee_representative_organization(X).
% r1555 BLLD_45-2019.D178.K3 (compiled)
may_supervise_implementing_member_rights_matters(X) :- grassroots_employee_representative_organization(X).
% r1556 BLLD_45-2019.D178.K4 (compiled)
may_represent(X) :- grassroots_employee_representative_organization(X), authorized_by_employee(X), during_complaint_settlement(X).
% r1557 BLLD_45-2019.D178.K4 (compiled)
may_represent(X) :- grassroots_employee_representative_organization(X), authorized_by_employee(X), during_individual_labor_dispute_settlement(X).
% r1558 BLLD_45-2019.D178.K5 (compiled)
may_organize_strike(X) :- grassroots_employee_representative_organization(X).
% r1559 BLLD_45-2019.D178.K5 (compiled)
may_lead_strike(X) :- grassroots_employee_representative_organization(X).
% r1560 BLLD_45-2019.D178.K6 (compiled)
may_receive_technical_support_from_lawful_orgs(X) :- grassroots_employee_representative_organization(X), grant_registration(X).
% r1561 BLLD_45-2019.D178.K6 (compiled)
may_learn_labor_laws_and_representation_activities(X) :- grassroots_employee_representative_organization(X), grant_registration(X).
% r1562 BLLD_45-2019.D178.K7 (compiled)
may_arrange_workplace(X) :- grassroots_employee_representative_organization(X).
% r1563 BLLD_45-2019.D178.K7 (compiled)
may_provide_info(X) :- grassroots_employee_representative_organization(X).
% r1564 BLLD_45-2019.D178.K7 (compiled)
may_ensure_necessary_conditions_for_rep_org(X) :- grassroots_employee_representative_organization(X).
% r1565 BLLD_45-2019.D179.K1 (compiled)
labor_dispute(X) :- dispute_over_rights_obligations_and_interests(X), establish_perform_or_terminate_labor_relations(X).
% r1566 BLLD_45-2019.D179.K1 (compiled)
labor_dispute(X) :- dispute_between_employee_representative_orgs(X).
% r1567 BLLD_45-2019.D179.K1 (compiled)
labor_dispute(X) :- dispute_from_relations_directly_related_to_labor(X).
% r1572 BLLD_45-2019.D179.K2.a (compiled_child_or)
collective_labor_dispute_over_rights(X) :- dispute_between_employee_rep_and_employer(X), differ_in_interpreting_and_implementing_rules(X).
% r1573 BLLD_45-2019.D179.K2.b (compiled_child_or)
collective_labor_dispute_over_rights(X) :- dispute_between_employee_rep_and_employer(X), differ_in_interpreting_and_implementing_labor_law(X).
% r1574 BLLD_45-2019.D179.K2.c (compiled_child_or)
collective_labor_dispute_over_rights(X) :- dispute_between_employee_rep_and_employer(X), discriminate_for_rep_org_activities(X), interfere_with_employee_representative_org(X), manipulate_employee_representative_org(X), violate_good_faith_bargaining_obligation(X).
% r1575 BLLD_45-2019.D179.K3.a (compiled)
labor_dispute_arises(X) :- during_collective_bargaining(X).
% r1576 BLLD_45-2019.D180.K1 (compiled)
respect_parties_self_determination_by_bargaining(X) :- during_labor_dispute_settlement(X).
% r1577 BLLD_45-2019.D180.K3 (compiled)
public_transparent_objective_timely_speedy_lawful(X) :- settle_labor_dispute(X).
% r1578 BLLD_45-2019.D180.K4 (compiled)
ensure_participation_of_parties_representatives(X) :- during_labor_dispute_settlement(X).
% r1579 BLLD_45-2019.D180.K5 (compiled)
settle_labor_dispute(X) :- competent_labor_dispute_settlement_entity(X), agreed_by_disputing_parties(X), request_by_disputing_party(X).
% r1580 BLLD_45-2019.D180.K5 (compiled)
settle_labor_dispute(X) :- competent_labor_dispute_settlement_entity(X), agreed_by_disputing_parties(X), at_proposal_of_competent_agency_org_individual(X).
% r1581 BLLD_45-2019.D182.K1.a (compiled)
may_directly_or_through_representative(X) :- parties(X).
% r1582 BLLD_45-2019.D182.K1.a (compiled)
may_participate_in_settlement_process(X) :- parties(X).
% r1583 BLLD_45-2019.D182.K1.b (compiled)
may_withdraw_request(X) :- parties(X).
% r1584 BLLD_45-2019.D182.K1.b (compiled)
may_change_request_content(X) :- parties(X).
% r1585 BLLD_45-2019.D182.K1.c (compiled)
may_request_change_of_dispute_settlement_person(X) :- parties(X), reason_to_believe_person_may_not_be_impartial(X).
% r1586 BLLD_45-2019.D182.K1.c (compiled)
may_request_change_of_dispute_settlement_person(X) :- parties(X), reason_to_believe_person_may_not_be_objective(X).
% r1587 BLLD_45-2019.D182.K2.a (compiled)
must_provide_documents_fully_and_timely(X) :- parties(X).
% r1588 BLLD_45-2019.D182.K2.a (compiled)
must_provide_evidence_fully_and_timely(X) :- parties(X).
% r1589 BLLD_45-2019.D182.K2.a (compiled)
must_prove_own_request(X) :- parties(X).
% r1590 BLLD_45-2019.D182.K2.b (compiled)
must_abide_by_reached_agreement(X) :- parties(X).
% r1591 BLLD_45-2019.D182.K2.b (compiled)
must_abide_by_labor_arbitration_council_decision(X) :- parties(X).
% r1592 BLLD_45-2019.D182.K2.b (compiled)
must_abide_by_effective_court_judgment_or_decision(X) :- parties(X).
% r1593 BLLD_45-2019.D183 (compiled)
may_request_parties_to_provide_documents_and_evidence(X) :- competent_labor_dispute_settlement_entity(X), within_scope_of_duties_and_powers(X).
% r1594 BLLD_45-2019.D183 (compiled)
may_solicit_expert_examination(X) :- competent_labor_dispute_settlement_entity(X), within_scope_of_duties_and_powers(X).
% r1595 BLLD_45-2019.D183 (compiled)
may_invite_witnesses(X) :- competent_labor_dispute_settlement_entity(X), within_scope_of_duties_and_powers(X).
% r1596 BLLD_45-2019.D183 (compiled)
may_invite_relevant_persons(X) :- competent_labor_dispute_settlement_entity(X), within_scope_of_duties_and_powers(X).
% r1597 BLLD_45-2019.D184.K1 (compiled)
labor_mediator(X) :- appoint(X).
% r1598 BLLD_45-2019.D184.K1 (compiled)
mediate_labor_dispute(X) :- labor_mediator(X), appoint(X).
% r1599 BLLD_45-2019.D184.K1 (compiled)
mediate_vocational_training_contract_dispute(X) :- labor_mediator(X), appoint(X).
% r1600 BLLD_45-2019.D184.K1 (compiled)
support_labor_relations_development(X) :- labor_mediator(X), appoint(X).
% r1601 BLLD_45-2019.D185.K1 (compiled)
decide_to_establish_labor_arbitration_council(X) :- chairperson_of_provincial_peoples_committee(X).
% r1602 BLLD_45-2019.D185.K1 (compiled)
appoint_council_chairperson(X) :- chairperson_of_provincial_peoples_committee(X).
% r1603 BLLD_45-2019.D185.K1 (compiled)
appoint_council_secretary(X) :- chairperson_of_provincial_peoples_committee(X).
% r1604 BLLD_45-2019.D185.K1 (compiled)
appoint_labor_arbitrators(X) :- chairperson_of_provincial_peoples_committee(X).
% r1606 BLLD_45-2019.D185.K2 (compiled)
decide_number_of_labor_arbitrators(X) :- chairperson_of_provincial_peoples_committee(X).
% r1608 BLLD_45-2019.D185.K2.a (compiled)
nominate_at_least_5_members(X) :- provincial_labor_agency(X).
% r1609 BLLD_45-2019.D185.K2.a (compiled)
leadership_representative(X) :- council_chairperson(X).
% r1610 BLLD_45-2019.D185.K2.a (compiled)
civil_servant_of_provincial_labor_agency(X) :- council_secretary(X).
% r1611 BLLD_45-2019.D185.K2.b (compiled)
nominate_at_least_5_members(X) :- provincial_trade_union(X).
% r1612 BLLD_45-2019.D185.K2.c (compiled)
jointly_nominate_at_least_5_members(X) :- provincial_employers_representative_organization(X).
% r1613 BLLD_45-2019.D185.K3.a (compiled)
labor_arbitrator(X) :- have_legal_knowledge(X), have_labor_relations_experience(X), reputable(X), impartial(X).
% r1614 BLLD_45-2019.D185.K3.b (compiled)
may_designate_person_from_own_organization(X) :- provincial_labor_agency_trade_union_employers_org(X), nominate_labor_arbitrators(X), applies_d185_k2(X).
% r1615 BLLD_45-2019.D185.K3.b (compiled)
may_designate_other_qualified_person_as_arbitrator(X) :- provincial_labor_agency_trade_union_employers_org(X), nominate_labor_arbitrators(X), applies_d185_k2(X).
% r1616 BLLD_45-2019.D185.K3.c (compiled)
perform_standing_duties_of_arbitration_council(X) :- council_secretary(X).
% r1617 BLLD_45-2019.D185.K3.c (compiled)
work_under_regime(X) :- labor_arbitrator(X).
% r1618 BLLD_45-2019.D185.K4 (compiled)
decide_to_establish_labor_arbitration_tribunal(X) :- labor_arbitration_council(X), request_labor_dispute_settlement(X), applies_d189(X).
% r1619 BLLD_45-2019.D185.K4 (compiled)
decide_to_establish_labor_arbitration_tribunal(X) :- labor_arbitration_council(X), request_labor_dispute_settlement(X), applies_d193(X).
% r1620 BLLD_45-2019.D185.K4 (compiled)
decide_to_establish_labor_arbitration_tribunal(X) :- labor_arbitration_council(X), request_labor_dispute_settlement(X), applies_d197(X).
% r1621 BLLD_45-2019.D185.K4 (compiled)
settle_labor_dispute(X) :- labor_arbitration_council(X), request_labor_dispute_settlement(X), applies_d189(X).
% r1622 BLLD_45-2019.D185.K4 (compiled)
settle_labor_dispute(X) :- labor_arbitration_council(X), request_labor_dispute_settlement(X), applies_d193(X).
% r1623 BLLD_45-2019.D185.K4 (compiled)
settle_labor_dispute(X) :- labor_arbitration_council(X), request_labor_dispute_settlement(X), applies_d197(X).
% r1624 BLLD_45-2019.D185.K4.a (compiled)
select_one_labor_arbitrator_from_list(X) :- representative_of_each_disputing_party(X).
% r1625 BLLD_45-2019.D185.K4.b (compiled)
jointly_select_head_of_arbitration_tribunal(X) :- labor_arbitrator_chosen_by_parties(X), applies_d185_k4_a(X).
% r1626 BLLD_45-2019.D185.K4.c (compiled)
settle_labor_dispute(X) :- jointly_select_one_arbitrator(X).
% r1627 BLLD_45-2019.D185.K4.c (compiled)
consists_of_only_one_selected_arbitrator(X) :- labor_arbitration_tribunal(X), jointly_select_one_arbitrator(X).
% r1628 BLLD_45-2019.D185.K5 (compiled)
work_on_collective_principle(X) :- labor_arbitration_tribunal(X), not blocked(r1628, X).
% r1629 BLLD_45-2019.D185.K5 (compiled)
decide_by_majority(X) :- labor_arbitration_tribunal(X), not blocked(r1629, X).
% r1630 BLLD_45-2019.D186 (compiled)
forbidden_take_unilateral_action_against_other_party(X) :- either_party(X), labor_dispute_being_settled_by_competent_entity(X), within_time_limit_prescribed_by_this_code(X).
% r1631 BLLD_45-2019.D189.K1 (compiled)
may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), based_on_consensus(X), not blocked(r1631, X).
% r1632 BLLD_45-2019.D189.K1 (compiled)
forbidden_simultaneously_request_court_settlement(X) :- parties(X), request_labor_arbitration_council_settlement(X), not blocked(r1632, X).
% r1633 BLLD_45-2019.D189.K2 (compiled)
must_established(X) :- labor_arbitration_tribunal(X), within_7_working_days_of_settlement_request(X), applies_d189_k1(X).
% r1634 BLLD_45-2019.D189.K2 (compiled)
must_settle_labor_dispute(X) :- labor_arbitration_tribunal(X), within_7_working_days_of_settlement_request(X), applies_d189_k1(X).
% r1635 BLLD_45-2019.D189.K3 (compiled)
must_issue_dispute_settlement_decision(X) :- labor_arbitration_tribunal(X), within_30_days_of_arbitration_tribunal_formation(X).
% r1636 BLLD_45-2019.D189.K3 (compiled)
must_send_to_disputing_parties(X) :- labor_arbitration_tribunal(X), within_30_days_of_arbitration_tribunal_formation(X).
% r1637 BLLD_45-2019.D189.K4 (compiled)
may_request_court_settlement(X) :- parties(X), time_limit_expires(X), not established(X), applies_d189_k2(X).
% r1638 BLLD_45-2019.D189.K4 (compiled)
may_request_court_settlement(X) :- parties(X), time_limit_expires(X), not issue_dispute_settlement_decision(X), applies_d189_k3(X).
% r1639 BLLD_45-2019.D189.K5 (compiled)
may_request_court_settlement(X) :- parties(X), -abide_by_labor_arbitration_council_decision(X).
% r1642 BLLD_45-2019.D190.K3 (compiled)
is_1_year_from_discovering_violation(X) :- court_individual_dispute_request_sol(X).
% r1643 BLLD_45-2019.D190.K4 (compiled)
-counted_in_individual_labor_dispute_sol(X) :- force_majeure_or_objective_obstacle_period(X), prove_force_majeure_preventing_timely_request(X), applies_d190(X).
% r1644 BLLD_45-2019.D193.K1 (compiled)
may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), based_on_consensus(X), -mediation_succeeds(X).
% r1645 BLLD_45-2019.D193.K1 (compiled)
may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), based_on_consensus(X), mediation_time_limit_expires(X), -conduct_mediation(X).
% r1646 BLLD_45-2019.D193.K1 (compiled)
may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), based_on_consensus(X), -implement_successful_mediation_agreement(X).
% r1647 BLLD_45-2019.D193.K2 (compiled)
must_established(X) :- labor_arbitration_tribunal(X), within_7_working_days_of_settlement_request(X), applies_d193_k1(X).
% r1648 BLLD_45-2019.D193.K2 (compiled)
must_settle_labor_dispute(X) :- labor_arbitration_tribunal(X), within_7_working_days_of_settlement_request(X), applies_d193_k1(X).
% r1649 BLLD_45-2019.D193.K3 (compiled)
must_issue_dispute_settlement_decision(X) :- labor_arbitration_tribunal(X), within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r1650 BLLD_45-2019.D193.K3 (compiled)
must_send_to_disputing_parties(X) :- labor_arbitration_tribunal(X), within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r1651 BLLD_45-2019.D193.K3 (compiled)
-issue_dispute_settlement_decision(X) :- labor_arbitration_tribunal(X), dispute_determined_to_involve_violation(X), applies_d179_k2_b(X).
% r1652 BLLD_45-2019.D193.K3 (compiled)
-issue_dispute_settlement_decision(X) :- labor_arbitration_tribunal(X), dispute_determined_to_involve_violation(X), applies_d179_k2_c(X).
% r1653 BLLD_45-2019.D193.K3 (compiled)
draw_up_minutes(X) :- labor_arbitration_tribunal(X), dispute_determined_to_involve_violation(X), applies_d179_k2_b(X).
% r1654 BLLD_45-2019.D193.K3 (compiled)
draw_up_minutes(X) :- labor_arbitration_tribunal(X), dispute_determined_to_involve_violation(X), applies_d179_k2_c(X).
% r1655 BLLD_45-2019.D193.K3 (compiled)
transfer_dossier_to_competent_authority(X) :- labor_arbitration_tribunal(X), dispute_determined_to_involve_violation(X), applies_d179_k2_b(X).
% r1656 BLLD_45-2019.D193.K3 (compiled)
transfer_dossier_to_competent_authority(X) :- labor_arbitration_tribunal(X), dispute_determined_to_involve_violation(X), applies_d179_k2_c(X).
% r1657 BLLD_45-2019.D193.K4 (compiled)
forbidden_simultaneously_request_court_settlement(X) :- parties(X), choose_arbitration_council_settlement(X), during_arbitration_council_dispute_settlement(X), applies_d193(X).
% r1658 BLLD_45-2019.D193.K5 (compiled)
may_request_court_settlement(X) :- parties(X), time_limit_expires(X), not established(X), applies_d193_k2(X).
% r1659 BLLD_45-2019.D193.K5 (compiled)
may_request_court_settlement(X) :- parties(X), time_limit_expires(X), not issue_dispute_settlement_decision(X), applies_d193_k3(X).
% r1660 BLLD_45-2019.D193.K6 (compiled)
may_request_court_settlement(X) :- parties(X), -abide_by_labor_arbitration_council_decision(X).
% r1664 BLLD_45-2019.D197.K1 (compiled)
may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), based_on_consensus(X), -mediation_succeeds(X).
% r1665 BLLD_45-2019.D197.K1 (compiled)
may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), based_on_consensus(X), mediation_time_limit_expires(X), -conduct_mediation(X).
% r1666 BLLD_45-2019.D197.K1 (compiled)
may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), based_on_consensus(X), -implement_successful_mediation_agreement(X).
% r1667 BLLD_45-2019.D197.K2 (compiled)
must_established(X) :- labor_arbitration_tribunal(X), within_7_working_days_of_settlement_request(X), applies_d197_k1(X).
% r1668 BLLD_45-2019.D197.K2 (compiled)
must_settle_labor_dispute(X) :- labor_arbitration_tribunal(X), within_7_working_days_of_settlement_request(X), applies_d197_k1(X).
% r1669 BLLD_45-2019.D197.K3 (compiled)
must_issue_dispute_settlement_decision(X) :- labor_arbitration_tribunal(X), within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r1670 BLLD_45-2019.D197.K3 (compiled)
must_send_to_disputing_parties(X) :- labor_arbitration_tribunal(X), within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r1671 BLLD_45-2019.D197.K4 (compiled)
forbidden_strike(X) :- employee_representative_organization(X), choose_arbitration_council_settlement(X), during_arbitration_council_dispute_settlement(X), applies_d197(X), not blocked(r1671, X).
% r1672 BLLD_45-2019.D197.K4 (compiled)
may_conduct_procedures(X) :- disputing_employee_representative_org(X), time_limit_expires(X), not established(X), applies_d197_k2(X), not blocked(r1672, X).
% r1673 BLLD_45-2019.D197.K4 (compiled)
may_strike(X) :- disputing_employee_representative_org(X), time_limit_expires(X), not established(X), applies_d197_k2(X), not blocked(r1673, X).
% r1674 BLLD_45-2019.D197.K4 (compiled)
may_conduct_procedures(X) :- disputing_employee_representative_org(X), time_limit_expires(X), not issue_dispute_settlement_decision(X), applies_d197_k3(X), not blocked(r1674, X).
% r1675 BLLD_45-2019.D197.K4 (compiled)
may_strike(X) :- disputing_employee_representative_org(X), time_limit_expires(X), not issue_dispute_settlement_decision(X), applies_d197_k3(X), not blocked(r1675, X).
% r1676 BLLD_45-2019.D197.K4 (compiled)
may_conduct_procedures(X) :- disputing_employee_representative_org(X), -abide_by_labor_arbitration_council_decision(X), not blocked(r1676, X).
% r1677 BLLD_45-2019.D197.K4 (compiled)
may_strike(X) :- disputing_employee_representative_org(X), -abide_by_labor_arbitration_council_decision(X), not blocked(r1677, X).
% r1678 BLLD_45-2019.D198 (compiled)
strike(X) :- temporary_voluntary_organized_work_stoppage(X), during_labor_dispute_settlement(X), organize_strike_action(X), lead_strike(X).
% r1679 BLLD_45-2019.D198 (compiled)
achieve_demands(X) :- employee(X), temporary_voluntary_organized_work_stoppage(X), during_labor_dispute_settlement(X), organize_strike_action(X), lead_strike(X).
% r1680 BLLD_45-2019.D199.K1 (compiled_child_or)
may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), -mediation_succeeds(X), not blocked(r1680, X).
% r1681 BLLD_45-2019.D199.K1 (compiled_child_or)
may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), mediation_time_limit_expires(X), -conduct_mediation(X), not blocked(r1681, X).
% r1682 BLLD_45-2019.D199.K2 (compiled_child_or)
may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), not established(X), not blocked(r1682, X).
% r1683 BLLD_45-2019.D199.K2 (compiled_child_or)
may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), established(X), not issue_dispute_settlement_decision(X), not blocked(r1683, X).
% r1684 BLLD_45-2019.D199.K2 (compiled_child_or)
may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), -abide_by_labor_arbitration_council_decision(X), not blocked(r1684, X).
% r1685 BLLD_45-2019.D199.K1 (compiled_child_or)
may_strike(X) :- interest_dispute_employee_rep_org(X), -mediation_succeeds(X), not blocked(r1685, X).
% r1686 BLLD_45-2019.D199.K1 (compiled_child_or)
may_strike(X) :- interest_dispute_employee_rep_org(X), mediation_time_limit_expires(X), -conduct_mediation(X), not blocked(r1686, X).
% r1687 BLLD_45-2019.D199.K2 (compiled_child_or)
may_strike(X) :- interest_dispute_employee_rep_org(X), not established(X), not blocked(r1687, X).
% r1688 BLLD_45-2019.D199.K2 (compiled_child_or)
may_strike(X) :- interest_dispute_employee_rep_org(X), established(X), not issue_dispute_settlement_decision(X), not blocked(r1688, X).
% r1689 BLLD_45-2019.D199.K2 (compiled_child_or)
may_strike(X) :- interest_dispute_employee_rep_org(X), -abide_by_labor_arbitration_council_decision(X), not blocked(r1689, X).
% r1690 BLLD_45-2019.D201.K1 (compiled)
must_collect_opinions(X) :- rep_org_entitled_to_organize_and_lead_strike(X), strike(X), applies_d198(X).
% r1693 BLLD_45-2019.D201.K2.b (compiled)
rep_org_plan_on_contents(X) :- applies_d202_k2_b(X).
% r1694 BLLD_45-2019.D201.K2.b (compiled)
rep_org_plan_on_contents(X) :- applies_d202_k2_c(X).
% r1695 BLLD_45-2019.D201.K2.b (compiled)
rep_org_plan_on_contents(X) :- applies_d202_k2_d(X).
% r1697 BLLD_45-2019.D201.K4 (compiled)
may_decide_strike_voting_time_place_method(X) :- employee_representative_organization(X).
% r1698 BLLD_45-2019.D201.K4 (compiled)
must_notify_at_least_1_day_on_strike_voting(X) :- employee_representative_organization(X).
% r1699 BLLD_45-2019.D201.K4 (compiled)
forbidden_affect_employers_normal_business(X) :- collect_opinions(X).
% r1700 BLLD_45-2019.D201.K4 (compiled)
forbidden_cause_difficulties(X) :- employer(X).
% r1701 BLLD_45-2019.D201.K4 (compiled)
forbidden_obstruct(X) :- employer(X).
% r1702 BLLD_45-2019.D201.K4 (compiled)
forbidden_interfere_with_strike_voting_process(X) :- employer(X).
% r1703 BLLD_45-2019.D202.K1 (compiled)
issue_written_strike_decision(X) :- employee_representative_organization(X), over_50_percent_consulted_agree_strike_content(X), applies_d201_k2(X).
% r1704 BLLD_45-2019.D202.K2.a (compiled)
must_strike_voting_result(X) :- strike_decision(X).
% r1705 BLLD_45-2019.D202.K2.b (compiled)
must_strike_start_time_and_location(X) :- strike_decision(X).
% r1706 BLLD_45-2019.D202.K2.c (compiled)
must_scope_of_strike(X) :- strike_decision(X).
% r1707 BLLD_45-2019.D202.K2.d (compiled)
must_employee_requests(X) :- strike_decision(X).
% r1708 BLLD_45-2019.D202.K2.dd (compiled)
must_strike_leader_rep_name_and_contact_address(X) :- strike_decision(X).
% r1709 BLLD_45-2019.D202.K3 (compiled)
must_send_strike_decision_to_employer_5_days_prior(X) :- rep_org_organizing_and_leading_strike(X).
% r1710 BLLD_45-2019.D202.K3 (compiled)
must_send_strike_decision_to_district_pc_5_days_prior(X) :- rep_org_organizing_and_leading_strike(X).
% r1711 BLLD_45-2019.D202.K3 (compiled)
must_send_strike_decision_to_prov_agency_5_days_prior(X) :- rep_org_organizing_and_leading_strike(X).
% r1712 BLLD_45-2019.D202.K4 (compiled)
organize_strike(X) :- employee_representative_organization(X), strike_start_time_arrives(X), -agree_to_settle_employee_requests(X).
% r1713 BLLD_45-2019.D202.K4 (compiled)
lead_strike(X) :- employee_representative_organization(X), strike_start_time_arrives(X), -agree_to_settle_employee_requests(X).
% r1714 BLLD_45-2019.D203.K1 (compiled)
may_continue_to_negotiate(X) :- parties(X).
% r1715 BLLD_45-2019.D203.K1 (compiled)
may_settle_collective_labor_dispute(X) :- parties(X).
% r1716 BLLD_45-2019.D203.K1 (compiled)
may_jointly_request_mediation_or_arbitration(X) :- parties(X).
% r1717 BLLD_45-2019.D203.K2.a (compiled)
may_withdraw_strike_decision(X) :- employee_representative_organization(X), not strike(X), organize_and_lead_strike(X), applies_d198(X).
% r1718 BLLD_45-2019.D203.K2.a (compiled)
may_end_strike(X) :- employee_representative_organization(X), strike(X), organize_and_lead_strike(X), applies_d198(X).
% r1719 BLLD_45-2019.D203.K2.b (compiled)
may_request_court_to_declare_strike_lawful(X) :- rep_org_entitled_to_organize_and_lead_strike(X), organize_and_lead_strike(X), applies_d198(X).
% r1720 BLLD_45-2019.D203.K3.a (compiled)
may_accept_all_or_part_of_requests(X) :- employer(X).
% r1721 BLLD_45-2019.D203.K3.a (compiled)
may_notify_strike_organizing_rep_org_in_writing(X) :- employer(X).
% r1722 BLLD_45-2019.D203.K3.b (compiled)
may_temporarily_close_workplace(X) :- employer(X), during_strike(X), -meet_conditions_to_maintain_normal_operations(X).
% r1723 BLLD_45-2019.D203.K3.b (compiled)
may_temporarily_close_workplace(X) :- employer(X), during_strike(X), protect_assets(X).
% r1724 BLLD_45-2019.D203.K3.c (compiled)
may_request_court_to_declare_strike_illegal(X) :- employer(X).
% r1725 BLLD_45-2019.D204.K1 (compiled)
illegal_strike(X) :- -fall_under_cases_permitted_to_strike(X), applies_d199(X).
% r1726 BLLD_45-2019.D204.K2 (compiled)
illegal_strike(X) :- -organize_and_lead_strike(X).
% r1727 BLLD_45-2019.D204.K3 (compiled)
illegal_strike(X) :- violate_strike_procedures(X).
% r1728 BLLD_45-2019.D204.K4 (compiled)
illegal_strike(X) :- collective_labor_dispute_being_settled(X).
% r1729 BLLD_45-2019.D204.K5 (compiled)
illegal_strike(X) :- strike(X), not strike(X), applies_d209(X).
% r1730 BLLD_45-2019.D204.K6 (compiled)
illegal_strike(X) :- have_decision_to_postpone_or_suspend_strike(X), applies_d210(X).
% r1731 BLLD_45-2019.D205.K1 (compiled_child_or)
must_publicly_post_workplace_closure_decision(X) :- employer(X), at_least_3_working_days_prior_to_workplace_closure(X), at_workplace(X), organize_strike(X), lead_strike(X).
% r1732 BLLD_45-2019.D205.K2 (compiled)
must_provincial_peoples_committee_of_closing_workplace(X) :- employer(X).
% r1733 BLLD_45-2019.D205.K3 (compiled)
must_district_peoples_committee_of_closing_workplace(X) :- employer(X).
% r1734 BLLD_45-2019.D206.K1 (compiled)
forbidden_temporarily_close_workplace(X) :- before_12_hours_prior_to_strike_start_time(X).
% r1735 BLLD_45-2019.D206.K2 (compiled)
forbidden_temporarily_close_workplace(X) :- stop_strike(X).
% r1736 BLLD_45-2019.D207.K1 (compiled)
may_receive_work_stoppage_wage_and_other_benefits(X) :- employee(X), -participate_in_strike(X), stop_working_due_to_strike(X).
% r1737 BLLD_45-2019.D207.K2 (compiled)
-receive_wage(X) :- employee(X), participate_in_strike(X), not have_other_agreement(X).
% r1738 BLLD_45-2019.D207.K2 (compiled)
-receive_other_benefits_under_law(X) :- employee(X), participate_in_strike(X), not have_other_agreement(X).
% r1749 BLLD_45-2019.D208.K4 (compiled)
forbidden_terminate_employment_contract(X) :- due_to_preparing_or_participating_in_strike(X).
% r1750 BLLD_45-2019.D208.K4 (compiled)
forbidden_discipline_employees_or_strike_leaders(X) :- due_to_preparing_or_participating_in_strike(X).
% r1751 BLLD_45-2019.D208.K4 (compiled)
forbidden_transfer_employees_or_strike_leaders(X) :- due_to_preparing_or_participating_in_strike(X).
% r1758 BLLD_45-2019.D209.K1 (compiled)
forbidden_strike(X) :- workplace_strike_threatens_defense(X).
% r1759 BLLD_45-2019.D209.K1 (compiled)
forbidden_strike(X) :- workplace_strike_threatens_security(X).
% r1760 BLLD_45-2019.D209.K1 (compiled)
forbidden_strike(X) :- workplace_strike_threatens_public_order(X).
% r1761 BLLD_45-2019.D209.K1 (compiled)
forbidden_strike(X) :- workplace_strike_threatens_human_health(X).
% r1762 BLLD_45-2019.D210.K1 (compiled)
decide_to_postpone_strike(X) :- chairperson_of_provincial_peoples_committee(X), deem_strike_poses_serious_damage_or_threat(X).
% r1763 BLLD_45-2019.D210.K1 (compiled)
decide_to_suspend_strike(X) :- chairperson_of_provincial_peoples_committee(X), deem_strike_poses_serious_damage_or_threat(X).
% r1764 BLLD_45-2019.D211 (compiled)
preside(X) :- chairperson_of_district_peoples_committee(X), within_12_hours_of_noncompliant_strike_notice(X).
% r1765 BLLD_45-2019.D211 (compiled)
direct_labor_agency_to_meet_parties(X) :- chairperson_of_district_peoples_committee(X), within_12_hours_of_noncompliant_strike_notice(X).
% r1766 BLLD_45-2019.D211 (compiled)
hear_opinions(X) :- within_12_hours_of_noncompliant_strike_notice(X).
% r1767 BLLD_45-2019.D211 (compiled)
support_parties_find_solutions(X) :- within_12_hours_of_noncompliant_strike_notice(X).
% r1768 BLLD_45-2019.D211 (compiled)
restore_business_operations_to_normal(X) :- within_12_hours_of_noncompliant_strike_notice(X).
% r1769 BLLD_45-2019.D211 (compiled)
draw_up_minutes(X) :- detect_law_violation(X).
% r1770 BLLD_45-2019.D211 (compiled)
handle_violators_under_law(X) :- detect_law_violation(X).
% r1771 BLLD_45-2019.D211 (compiled)
recommend_competent_authority_to_handle_violators(X) :- detect_law_violation(X).
% r1772 BLLD_45-2019.D211 (compiled)
guide_parties_in_labor_dispute_settlement(X) :- depending_on_labor_dispute_type(X).
% r1773 BLLD_45-2019.D211 (compiled)
support_parties_in_labor_dispute_settlement(X) :- depending_on_labor_dispute_type(X).
% r1797 BLLD_45-2019.D212.K5 (compiled)
settle_labor_dispute(X) :- under_provisions_of_law(X).
% r1802 BLLD_45-2019.D214.K3 (compiled)
guide_application_of_labor_osh_standards(X) :- labor_inspectorate(X).
% r1803 BLLD_45-2019.D214.K4 (compiled)
settle_labor_complaints_and_denunciations(X) :- under_provisions_of_law(X).
% r1804 BLLD_45-2019.D214.K5 (compiled)
handle(X) :- labor_inspectorate(X), within_authority(X).
% r1805 BLLD_45-2019.D214.K5 (compiled)
recommend_handling_labor_law_violations(X) :- labor_inspectorate(X).
% r1806 BLLD_45-2019.D216 (compiled)
may_inspect_place_under_inspection_decision(X) :- labor_inspectorate(X).
% r1807 BLLD_45-2019.D216 (compiled)
may_investigate_place_under_inspection_decision(X) :- labor_inspectorate(X).
% r1808 BLLD_45-2019.D216 (compiled)
may_neg_give_advance_notice(X) :- labor_inspectorate(X), conduct_unscheduled_inspection(X), under_decision_of_competent_person(X), emergency_threatening_worker_safety_or_dignity(X), at_workplace(X).
% r1809 BLLD_45-2019.D217.K1 (compiled)
disciplined(X) :- person(X), violate_provisions_of_this_code(X), based_on_nature_and_severity_of_violation(X).
% r1810 BLLD_45-2019.D217.K1 (compiled)
administratively_sanctioned(X) :- person(X), violate_provisions_of_this_code(X), based_on_nature_and_severity_of_violation(X).
% r1811 BLLD_45-2019.D217.K1 (compiled)
criminally_prosecuted(X) :- person(X), violate_provisions_of_this_code(X), based_on_nature_and_severity_of_violation(X).
% r1812 BLLD_45-2019.D217.K1 (compiled)
must_compensate(X) :- person(X), violate_provisions_of_this_code(X), cause_damage(X), under_provisions_of_law(X).
% r1813 BLLD_45-2019.D217.K2 (compiled)
must_stop_strike(X) :- employee_participating_in_strike(X), court_decision_declaring_strike_illegal(X).
% r1814 BLLD_45-2019.D217.K2 (compiled)
must_return_to_work(X) :- employee_participating_in_strike(X), court_decision_declaring_strike_illegal(X).
% r1815 BLLD_45-2019.D217.K2 (compiled)
may_handle_labor_discipline_violation(X) :- employee(X), court_decision_declaring_strike_illegal(X), -stop_strike(X), -return_to_work(X), based_on_severity_of_violation(X), under_provisions_of_labor_law(X).
% r1816 BLLD_45-2019.D217.K2 (compiled)
must_compensate(X) :- employee_representative_organization(X), illegal(X), cause_damage(X), organize_and_lead_strike(X), under_provisions_of_law(X).
% r1817 BLLD_45-2019.D217.K3 (compiled)
administratively_penalized_or_prosecuted(X) :- based_on_severity_of_violation(X), abuse_strike_disturb_order_damage_assets(X).
% r1818 BLLD_45-2019.D217.K3 (compiled)
administratively_penalized_or_prosecuted(X) :- based_on_severity_of_violation(X), obstruct_strike_right_incite_coerce_employees(X).
% r1819 BLLD_45-2019.D217.K3 (compiled)
administratively_penalized_or_prosecuted(X) :- based_on_severity_of_violation(X), victimize_or_retaliate_strikers_or_leaders(X).
% r1820 BLLD_45-2019.D217.K3 (compiled)
must_compensate(X) :- cause_damage(X), under_provisions_of_law(X), abuse_strike_disturb_order_damage_assets(X).
% r1821 BLLD_45-2019.D217.K3 (compiled)
must_compensate(X) :- cause_damage(X), under_provisions_of_law(X), obstruct_strike_right_incite_coerce_employees(X).
% r1822 BLLD_45-2019.D217.K3 (compiled)
must_compensate(X) :- cause_damage(X), under_provisions_of_law(X), victimize_or_retaliate_strikers_or_leaders(X).
% r1823 BLLD_45-2019.D218 (compiled)
implement_provisions_of_this_code(X) :- employer(X), employ_fewer_than_10_employees(X).
% r1824 BLLD_45-2019.D104.K1 (pointer_def)
applies_d104(X) :- reward_in_money_assets_or_other_forms(X), based_on_business_results_and_work_completion(X).
% r1825 BLLD_45-2019.D104.K1 (pointer_def)
applies_d104(X) :- has_grassroots_employee_representative_org(X), consult_grassroots_employee_representative_org(X).
% r1826 BLLD_45-2019.D104.K1 (pointer_def)
applies_d104(X) :- has_grassroots_employee_representative_org(X), consult_grassroots_employee_representative_org(X), at_workplace(X).
% r1827 BLLD_45-2019.D105.K1 (pointer_def)
applies_d105(X) :- up_to_8_hours_per_day(X).
% r1828 BLLD_45-2019.D105.K1 (pointer_def)
applies_d105(X) :- up_to_48_hours_per_week(X).
% r1829 BLLD_45-2019.D105.K1 (pointer_def)
applies_d105(X) :- may_stipulate_working_hours_by_day_or_week(X).
% r1830 BLLD_45-2019.D105.K1 (pointer_def)
applies_d105(X) :- must_notify_employees(X).
% r1831 BLLD_45-2019.D105.K1 (pointer_def)
applies_d105(X) :- on_a_weekly_basis(X).
% r1832 BLLD_45-2019.D105.K1 (pointer_def)
applies_d105(X) :- encourage_40_hour_workweek(X).
% r1833 BLLD_45-2019.D105.K1 (pointer_def)
applies_d105(X) :- under_national_standards_and_relevant_laws(X).
% r1834 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- produce_textile_garment_leather_electronics(X).
% r1835 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- process_for_export_textile_garment_electronics(X).
% r1836 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- process_agriculture_forestry_fishery_salt(X).
% r1837 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- produce_supply_electricity_telecom_oil_water(X).
% r1838 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- handle_work_requiring_highly_skilled_labor(X), -supply_sufficiently_and_timely(X).
% r1839 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- handle_urgent_seasonal_work(X).
% r1840 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- handle_unforeseen_work_due_to_objective_factors(X).
% r1841 BLLD_45-2019.D107.K3 (pointer_def)
applies_d107_k3(X) :- other_cases_prescribed_by_government(X).
% r1842 BLLD_45-2019.D109.K1 (pointer_def)
applies_d109_k1(X) :- work_at_least_6_hours_per_day(X), under_working_hours(X).
% r1843 BLLD_45-2019.D109.K1 (pointer_def)
applies_d109_k1(X) :- work_at_night(X).
% r1844 BLLD_45-2019.D109.K1 (pointer_def)
applies_d109_k1(X) :- work_continuously_for_at_least_6_hours(X), on_a_shift_basis(X).
% r1845 BLLD_45-2019.D112.K1 (pointer_def)
applies_d112_k1(X) :- international_labor_day_holiday_1_day(X).
% r1846 BLLD_45-2019.D112.K1.b (pointer_def)
applies_d112_k1_b(X) :- may_lunar_new_year_holiday_5_days(X).
% r1847 BLLD_45-2019.D112.K1.dd (pointer_def)
applies_d112_k1_dd(X) :- may_national_day_holiday_2_days(X).
% r1848 BLLD_45-2019.D113.K1 (pointer_def)
applies_d113_k1(X) :- work_full_12_months(X).
% r1849 BLLD_45-2019.D113.K1 (pointer_def)
applies_d113_k1(X) :- under_normal_working_conditions(X).
% r1850 BLLD_45-2019.D113.K1 (pointer_def)
applies_d113_k1(X) :- minor_employee(X).
% r1851 BLLD_45-2019.D113.K1 (pointer_def)
applies_d113_k1(X) :- disabled_employee(X).
% r1852 BLLD_45-2019.D113.K1 (pointer_def)
applies_d113_k1(X) :- do_heavy_hazardous_dangerous_work(X).
% r1853 BLLD_45-2019.D113.K1 (pointer_def)
applies_d113_k1(X) :- do_particularly_heavy_hazardous_dangerous_work(X).
% r1854 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- must_issue_internal_labor_regulations(X).
% r1855 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- employ_at_least_10_employees(X).
% r1856 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- forbidden_contrary_to_labor_law_and_relevant_laws(X).
% r1857 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- working_hours_and_rest_periods(X).
% r1858 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- workplace_order(X).
% r1859 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- occupational_safety_and_health(X).
% r1860 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- prevent_and_combat_workplace_sexual_harassment(X).
% r1861 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- procedures_to_handle_workplace_sexual_harassment(X).
% r1862 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- protect_assets_secrets_and_intellectual_property(X).
% r1863 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- cases_of_temporary_transfer_to_other_work(X).
% r1864 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- labor_discipline_violations(X).
% r1865 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- forms_of_labor_discipline(X).
% r1866 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- material_liability(X).
% r1867 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- person_authorized_to_handle_labor_discipline(X).
% r1868 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- has_grassroots_employee_representative_org(X), issue_internal_labor_regulations(X).
% r1869 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- has_grassroots_employee_representative_org(X), amend_internal_labor_regulations(X).
% r1870 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- has_grassroots_employee_representative_org(X), supplement_internal_labor_regulations(X).
% r1871 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- must_notified(X).
% r1872 BLLD_45-2019.D118.K1 (pointer_def)
applies_d118(X) :- at_necessary_places_at_workplace(X).
% r1873 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- take_sick_leave(X).
% r1874 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- take_convalescence_leave(X).
% r1875 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- take_leave_with_employer_consent(X).
% r1876 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- held_in_custody(X).
% r1877 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- temporarily_detained(X).
% r1878 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- await_violation_investigation_result(X).
% r1879 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- pregnant(X).
% r1880 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- on_maternity_leave(X).
% r1881 BLLD_45-2019.D122.K4 (pointer_def)
applies_d122_k4(X) :- raise_child_under_12_months(X).
% r1882 BLLD_45-2019.D126.K1 (pointer_def)
applies_d126(X) :- -continue_to_violate_labor_discipline(X), reprimanded_after_3_months(X).
% r1883 BLLD_45-2019.D126.K1 (pointer_def)
applies_d126(X) :- -continue_to_violate_labor_discipline(X), extend_wage_increase_period_after_6_months(X).
% r1884 BLLD_45-2019.D126.K1 (pointer_def)
applies_d126(X) :- -continue_to_violate_labor_discipline(X), disciplined_by_demotion_after_3_years(X).
% r1885 BLLD_45-2019.D126.K1 (pointer_def)
applies_d126(X) :- disciplined_by_extending_wage_increase_period(X), serve_half_of_term(X), show_improvement(X).
% r1886 BLLD_45-2019.D128.K1 (pointer_def)
applies_d128_k1(X) :- violation_case_has_complex_circumstances(X), deem_continued_work_hinders_verification(X).
% r1887 BLLD_45-2019.D128.K1 (pointer_def)
applies_d128_k1(X) :- consult_grassroots_employee_representative_org(X).
% r1888 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- damage_tools_or_equipment(X), under_provisions_of_law(X).
% r1889 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- damage_tools_or_equipment(X), under_internal_regulations_of_employer(X).
% r1890 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- cause_other_damage_to_employer_assets(X), under_provisions_of_law(X).
% r1891 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- cause_other_damage_to_employer_assets(X), under_internal_regulations_of_employer(X).
% r1892 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- cause_minor_damage_up_to_10_months_minimum_wage(X), negligent(X).
% r1893 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- at_market_price_or_under_labor_regulations(X), lose_tools(X).
% r1894 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- at_market_price_or_under_labor_regulations(X), lose_equipment(X).
% r1895 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- at_market_price_or_under_labor_regulations(X), lose_employer_assets(X).
% r1896 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- at_market_price_or_under_labor_regulations(X), lose_other_assets_assigned_by_employer(X).
% r1897 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- at_market_price_or_under_labor_regulations(X), consume_materials_exceeding_permitted_norm(X).
% r1898 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- have_responsibility_contract(X), under_responsibility_contract(X).
% r1899 BLLD_45-2019.D129.K1 (pointer_def)
applies_d129(X) :- due_to_force_majeure_or_unforeseen_disaster(X).
% r1900 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138(X) :- pregnant(X), medical_cert_work_adversely_affects_fetus(X).
% r1901 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138(X) :- unilaterally_terminate_employment_contract(X).
% r1902 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138(X) :- suspend_employment_contract_performance(X).
% r1903 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138(X) :- suspend_employment_contract_performance(X).
% r1904 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138(X) :- -has_medical_prescription_for_leave_period(X).
% r1905 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138_k1(X) :- pregnant(X), medical_cert_work_adversely_affects_fetus(X).
% r1906 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138_k1(X) :- unilaterally_terminate_employment_contract(X).
% r1907 BLLD_45-2019.D138.K1 (pointer_def)
applies_d138_k1(X) :- suspend_employment_contract_performance(X).
% r1908 BLLD_45-2019.D139.K1 (pointer_def)
applies_d139_k1(X) :- may_take_6_months_maternity_leave(X).
% r1909 BLLD_45-2019.D139.K1 (pointer_def)
applies_d139_k1(X) :- prenatal_leave_up_to_2_months(X).
% r1910 BLLD_45-2019.D139.K1 (pointer_def)
applies_d139_k1(X) :- give_birth_to_twins_or_more(X).
% r1911 BLLD_45-2019.D139.K3 (pointer_def)
applies_d139_k3(X) :- maternity_leave_period_expires(X), has_demand(X), agree_with_employer(X).
% r1912 BLLD_45-2019.D139.K5 (pointer_def)
applies_d139_k5(X) :- wife_gives_birth(X), under_social_insurance_law(X).
% r1913 BLLD_45-2019.D139.K5 (pointer_def)
applies_d139_k5(X) :- adopt_child_under_6_months(X), under_social_insurance_law(X).
% r1914 BLLD_45-2019.D139.K5 (pointer_def)
applies_d139_k5(X) :- act_as_surrogate_mother(X), under_social_insurance_law(X).
% r1915 BLLD_45-2019.D139.K5 (pointer_def)
applies_d139_k5(X) :- intended_mother(X), under_social_insurance_law(X).
% r1916 BLLD_45-2019.D142.K1 (pointer_def)
applies_d142_k1(X) :- issue_list_of_jobs_affecting_reproduction(X).
% r1917 BLLD_45-2019.D143.K3 (pointer_def)
applies_d143_k3(X) :- may_perform_light_work_on_molisa_list(X).
% r1918 BLLD_45-2019.D145.K3 (pointer_def)
applies_d145_k3(X) :- not art_physical_training_and_sports_jobs(X).
% r1919 BLLD_45-2019.D145.K3 (pointer_def)
applies_d145_k3(X) :- art_physical_training_and_sports_jobs(X), -harm_development_of_person_under_13(X).
% r1920 BLLD_45-2019.D147.K1 (pointer_def)
applies_d147(X) :- other_workplace_harming_development_of_minor(X).
% r1921 BLLD_45-2019.D15.K1 (pointer_def)
applies_d15_k1(X) :- voluntary_equal_goodwill_cooperative_honest(X).
% r1922 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- work_permit_term_expires(X).
% r1923 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- terminate_employment_contract(X).
% r1924 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- -contract_contents_match_work_permit(X).
% r1925 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- -work_according_to_work_permit_contents(X).
% r1926 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- time_limit_expires(X).
% r1927 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- terminate(X).
% r1928 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- foreign_notice_ceasing_worker_assignment(X).
% r1929 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- employ_foreign_worker(X), cease_operations(X).
% r1930 BLLD_45-2019.D156.K1 (pointer_def)
applies_d156(X) :- revoke_work_permit(X).
% r1931 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_job(X).
% r1932 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_workplace(X).
% r1933 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_working_conditions(X).
% r1934 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_working_hours(X).
% r1935 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_rest_periods(X).
% r1936 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_safety_and_health(X).
% r1937 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_wages(X).
% r1938 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_wage_payment_form(X).
% r1939 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_social_insurance(X).
% r1940 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_health_insurance(X).
% r1941 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_unemployment_insurance(X).
% r1942 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_business_tech_secrets(X).
% r1943 BLLD_45-2019.D16.K1 (pointer_def)
applies_d16_k1(X) :- must_provide_truthful_info_on_other_contract_matters(X).
% r1944 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_full_name(X).
% r1945 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_date_of_birth(X).
% r1946 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_gender(X).
% r1947 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_place_of_residence(X).
% r1948 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_education_level(X).
% r1949 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_occupational_skills(X).
% r1950 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_health_status(X).
% r1951 BLLD_45-2019.D16.K2 (pointer_def)
applies_d16_k2(X) :- must_provide_truthful_info_on_other_requested_matters(X).
% r1952 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- satisfy_social_insurance_contribution_duration(X), reach_retirement_age(X).
% r1953 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- under_normal_working_conditions(X).
% r1954 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- from_2021(X), under_normal_working_conditions(X).
% r1955 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- under_normal_working_conditions(X).
% r1956 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- suffer_working_capacity_reduction(X), not law_has_other_provisions(X).
% r1957 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- do_particularly_heavy_hazardous_dangerous_work(X), not law_has_other_provisions(X).
% r1958 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- do_heavy_hazardous_dangerous_work(X), not law_has_other_provisions(X).
% r1959 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- work_in_extremely_difficult_socio_economic_area(X), not law_has_other_provisions(X).
% r1960 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- have_high_technical_professional_qualifications(X), not have_other_provisions(X).
% r1961 BLLD_45-2019.D169.K1 (pointer_def)
applies_d169(X) :- some_special_cases(X), not have_other_provisions(X).
% r1962 BLLD_45-2019.D169.K2 (pointer_def)
applies_d169_k2(X) :- under_normal_working_conditions(X).
% r1963 BLLD_45-2019.D169.K2 (pointer_def)
applies_d169_k2(X) :- from_2021(X), under_normal_working_conditions(X).
% r1964 BLLD_45-2019.D169.K2 (pointer_def)
applies_d169_k2(X) :- under_normal_working_conditions(X).
% r1965 BLLD_45-2019.D170.K1 (pointer_def)
applies_d170_k1(X) :- under_provisions_of_trade_union_law(X).
% r1966 BLLD_45-2019.D170.K2 (pointer_def)
applies_d170_k2(X) :- may_establish_employee_representative_organization(X).
% r1967 BLLD_45-2019.D170.K2 (pointer_def)
applies_d170_k2(X) :- may_join_employee_representative_organization(X).
% r1968 BLLD_45-2019.D170.K2 (pointer_def)
applies_d170_k2(X) :- may_operate_in_employees_organization_at_enterprise(X).
% r1969 BLLD_45-2019.D174.K1.b (pointer_def)
applies_d174_k1_b(X) :- must_aim_to_protect_members_lawful_rights(X).
% r1970 BLLD_45-2019.D174.K1.b (pointer_def)
applies_d174_k1_b(X) :- must_aim_to_settle_issues_with_employer(X).
% r1971 BLLD_45-2019.D174.K1.b (pointer_def)
applies_d174_k1_b(X) :- must_aim_to_build_harmonious_labor_relations(X).
% r1972 BLLD_45-2019.D179.K2.b (pointer_def)
applies_d179_k2_b(X) :- differ_in_interpreting_and_implementing_labor_law(X).
% r1973 BLLD_45-2019.D179.K2.c (pointer_def)
applies_d179_k2_c(X) :- discriminate_for_rep_org_activities(X), interfere_with_employee_representative_org(X), manipulate_employee_representative_org(X), violate_good_faith_bargaining_obligation(X).
% r1974 BLLD_45-2019.D185.K2 (pointer_def)
applies_d185_k2(X) :- decide_number_of_labor_arbitrators(X).
% r1975 BLLD_45-2019.D185.K2 (pointer_def)
applies_d185_k2(X) :- at_least_15_labor_arbitrators(X).
% r1976 BLLD_45-2019.D185.K2 (pointer_def)
applies_d185_k2(X) :- nominate_at_least_5_members(X).
% r1977 BLLD_45-2019.D185.K2 (pointer_def)
applies_d185_k2(X) :- leadership_representative(X).
% r1978 BLLD_45-2019.D185.K2 (pointer_def)
applies_d185_k2(X) :- civil_servant_of_provincial_labor_agency(X).
% r1979 BLLD_45-2019.D185.K2 (pointer_def)
applies_d185_k2(X) :- nominate_at_least_5_members(X).
% r1980 BLLD_45-2019.D185.K2 (pointer_def)
applies_d185_k2(X) :- jointly_nominate_at_least_5_members(X).
% r1981 BLLD_45-2019.D185.K4.a (pointer_def)
applies_d185_k4_a(X) :- select_one_labor_arbitrator_from_list(X).
% r1982 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189(X) :- based_on_consensus(X), not blocked(r1982, X).
% r1983 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189(X) :- request_labor_arbitration_council_settlement(X), not blocked(r1983, X).
% r1984 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189(X) :- within_7_working_days_of_settlement_request(X), not blocked(r1984, X).
% r1985 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189(X) :- within_30_days_of_arbitration_tribunal_formation(X), not blocked(r1985, X).
% r1986 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189(X) :- time_limit_expires(X), not established(X), not blocked(r1986, X).
% r1987 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189(X) :- time_limit_expires(X), not issue_dispute_settlement_decision(X), not blocked(r1987, X).
% r1988 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189(X) :- -abide_by_labor_arbitration_council_decision(X), not blocked(r1988, X).
% r1989 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189_k1(X) :- based_on_consensus(X), not blocked(r1989, X).
% r1990 BLLD_45-2019.D189.K1 (pointer_def)
applies_d189_k1(X) :- request_labor_arbitration_council_settlement(X), not blocked(r1990, X).
% r1991 BLLD_45-2019.D189.K2 (pointer_def)
applies_d189_k2(X) :- within_7_working_days_of_settlement_request(X).
% r1992 BLLD_45-2019.D189.K3 (pointer_def)
applies_d189_k3(X) :- within_30_days_of_arbitration_tribunal_formation(X).
% r1993 BLLD_45-2019.D190.K1 (pointer_def)
applies_d190(X) :- labor_mediator_request_sol_6_months(X).
% r1994 BLLD_45-2019.D190.K1 (pointer_def)
applies_d190(X) :- labor_arbitration_request_sol_9_months(X).
% r1995 BLLD_45-2019.D190.K1 (pointer_def)
applies_d190(X) :- is_1_year_from_discovering_violation(X).
% r1996 BLLD_45-2019.D190.K1 (pointer_def)
applies_d190(X) :- prove_force_majeure_preventing_timely_request(X).
% r1997 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- based_on_consensus(X), -mediation_succeeds(X).
% r1998 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- based_on_consensus(X), mediation_time_limit_expires(X), -conduct_mediation(X).
% r1999 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- based_on_consensus(X), -implement_successful_mediation_agreement(X).
% r2000 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- within_7_working_days_of_settlement_request(X).
% r2001 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r2002 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- dispute_determined_to_involve_violation(X).
% r2003 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- choose_arbitration_council_settlement(X), during_arbitration_council_dispute_settlement(X).
% r2004 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- time_limit_expires(X), not established(X).
% r2005 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- time_limit_expires(X), not issue_dispute_settlement_decision(X).
% r2006 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193(X) :- -abide_by_labor_arbitration_council_decision(X).
% r2007 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193_k1(X) :- based_on_consensus(X), -mediation_succeeds(X).
% r2008 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193_k1(X) :- based_on_consensus(X), mediation_time_limit_expires(X), -conduct_mediation(X).
% r2009 BLLD_45-2019.D193.K1 (pointer_def)
applies_d193_k1(X) :- based_on_consensus(X), -implement_successful_mediation_agreement(X).
% r2010 BLLD_45-2019.D193.K2 (pointer_def)
applies_d193_k2(X) :- within_7_working_days_of_settlement_request(X).
% r2011 BLLD_45-2019.D193.K3 (pointer_def)
applies_d193_k3(X) :- within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r2012 BLLD_45-2019.D193.K3 (pointer_def)
applies_d193_k3(X) :- dispute_determined_to_involve_violation(X).
% r2013 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- based_on_consensus(X), -mediation_succeeds(X).
% r2014 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- based_on_consensus(X), mediation_time_limit_expires(X), -conduct_mediation(X).
% r2015 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- based_on_consensus(X), -implement_successful_mediation_agreement(X).
% r2016 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- within_7_working_days_of_settlement_request(X).
% r2017 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r2018 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- choose_arbitration_council_settlement(X), during_arbitration_council_dispute_settlement(X).
% r2019 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- time_limit_expires(X), not established(X).
% r2020 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- time_limit_expires(X), not issue_dispute_settlement_decision(X).
% r2021 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197(X) :- -abide_by_labor_arbitration_council_decision(X).
% r2022 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197_k1(X) :- based_on_consensus(X), -mediation_succeeds(X).
% r2023 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197_k1(X) :- based_on_consensus(X), mediation_time_limit_expires(X), -conduct_mediation(X).
% r2024 BLLD_45-2019.D197.K1 (pointer_def)
applies_d197_k1(X) :- based_on_consensus(X), -implement_successful_mediation_agreement(X).
% r2025 BLLD_45-2019.D197.K2 (pointer_def)
applies_d197_k2(X) :- within_7_working_days_of_settlement_request(X).
% r2026 BLLD_45-2019.D197.K3 (pointer_def)
applies_d197_k3(X) :- within_30_days_of_arbitration_tribunal_formation(X), base_on(X).
% r2027 BLLD_45-2019.D198 (pointer_def)
applies_d198(X) :- temporary_voluntary_organized_work_stoppage(X), during_labor_dispute_settlement(X), organize_strike_action(X), lead_strike(X).
% r2028 BLLD_45-2019.D199 (pointer_def)
applies_d199(X) :- -mediation_succeeds(X), not blocked(r2028, X).
% r2029 BLLD_45-2019.D199 (pointer_def)
applies_d199(X) :- mediation_time_limit_expires(X), -conduct_mediation(X), not blocked(r2029, X).
% r2030 BLLD_45-2019.D199 (pointer_def)
applies_d199(X) :- not established(X), not blocked(r2030, X).
% r2031 BLLD_45-2019.D199 (pointer_def)
applies_d199(X) :- established(X), not issue_dispute_settlement_decision(X), not blocked(r2031, X).
% r2032 BLLD_45-2019.D199 (pointer_def)
applies_d199(X) :- -abide_by_labor_arbitration_council_decision(X), not blocked(r2032, X).
% r2033 BLLD_45-2019.D20.K1.b (pointer_def)
applies_d20_k1_b(X) :- specify_term_up_to_36_months_from_effective_date(X).
% r2034 BLLD_45-2019.D201.K2 (pointer_def)
applies_d201_k2(X) :- agree_to_strike(X).
% r2035 BLLD_45-2019.D201.K2 (pointer_def)
applies_d201_k2(X) :- -agree_to_strike(X).
% r2036 BLLD_45-2019.D201.K2 (pointer_def)
applies_d201_k2(X) :- rep_org_plan_on_contents(X).
% r2037 BLLD_45-2019.D202.K2.b (pointer_def)
applies_d202_k2_b(X) :- must_strike_start_time_and_location(X).
% r2038 BLLD_45-2019.D202.K2.c (pointer_def)
applies_d202_k2_c(X) :- must_scope_of_strike(X).
% r2039 BLLD_45-2019.D202.K2.d (pointer_def)
applies_d202_k2_d(X) :- must_employee_requests(X).
% r2040 BLLD_45-2019.D209.K1 (pointer_def)
applies_d209(X) :- workplace_strike_threatens_defense(X).
% r2041 BLLD_45-2019.D209.K1 (pointer_def)
applies_d209(X) :- workplace_strike_threatens_security(X).
% r2042 BLLD_45-2019.D209.K1 (pointer_def)
applies_d209(X) :- workplace_strike_threatens_public_order(X).
% r2043 BLLD_45-2019.D209.K1 (pointer_def)
applies_d209(X) :- workplace_strike_threatens_human_health(X).
% r2044 BLLD_45-2019.D210.K1 (pointer_def)
applies_d210(X) :- deem_strike_poses_serious_damage_or_threat(X).
% r2045 BLLD_45-2019.D29.K1 (pointer_def)
applies_d29_k1(X) :- face_unexpected_difficulties_or_business_needs(X).
% r2046 BLLD_45-2019.D29.K1 (pointer_def)
applies_d29_k1(X) :- transfer_to_other_work_over_60_days_in_year(X), agree_in_writing(X).
% r2047 BLLD_45-2019.D29.K1 (pointer_def)
applies_d29_k1(X) :- in_internal_labor_regulations(X).
% r2048 BLLD_45-2019.D31 (pointer_def)
applies_d31(X) :- within_15_days_from_contract_suspension_expiry(X), not have_agreement(X), not have_other_provisions(X).
% r2049 BLLD_45-2019.D31 (pointer_def)
applies_d31(X) :- within_15_days_from_contract_suspension_expiry(X), have_remaining_term(X), not have_agreement(X), not have_other_provisions(X).
% r2050 BLLD_45-2019.D34.K1 (pointer_def)
applies_d34_k1(X) :- expire(X), not blocked(r2050, X).
% r2051 BLLD_45-2019.D34.K10 (pointer_def)
applies_d34_k10(X) :- unilaterally_terminate_employment_contract(X).
% r2052 BLLD_45-2019.D34.K11 (pointer_def)
applies_d34_k11(X) :- lay_off(X).
% r2053 BLLD_45-2019.D34.K2 (pointer_def)
applies_d34_k2(X) :- complete_work_under_employment_contract(X).
% r2054 BLLD_45-2019.D34.K3 (pointer_def)
applies_d34_k3(X) :- agree_to_terminate_employment_contract(X).
% r2055 BLLD_45-2019.D34.K4 (pointer_def)
applies_d34_k4(X) :- sentenced_to_imprisonment(X), -granted_suspended_sentence(X).
% r2056 BLLD_45-2019.D34.K4 (pointer_def)
applies_d34_k4(X) :- sentenced_to_imprisonment(X), -released_under_criminal_procedure_code_328_5(X).
% r2057 BLLD_45-2019.D34.K4 (pointer_def)
applies_d34_k4(X) :- sentenced_to_death(X).
% r2058 BLLD_45-2019.D34.K4 (pointer_def)
applies_d34_k4(X) :- banned_from_work_in_employment_contract(X), under_effective_court_judgment_or_decision(X).
% r2059 BLLD_45-2019.D34.K6 (pointer_def)
applies_d34_k6(X) :- die(X).
% r2060 BLLD_45-2019.D34.K6 (pointer_def)
applies_d34_k6(X) :- court_declared_loss_of_civil_act_capacity(X).
% r2061 BLLD_45-2019.D34.K6 (pointer_def)
applies_d34_k6(X) :- court_declared_missing(X).
% r2062 BLLD_45-2019.D34.K6 (pointer_def)
applies_d34_k6(X) :- court_declared_dead(X).
% r2063 BLLD_45-2019.D34.K7 (pointer_def)
applies_d34_k7(X) :- pass_away(X).
% r2064 BLLD_45-2019.D34.K7 (pointer_def)
applies_d34_k7(X) :- court_declared_loss_of_civil_act_capacity(X).
% r2065 BLLD_45-2019.D34.K7 (pointer_def)
applies_d34_k7(X) :- court_declared_missing(X).
% r2066 BLLD_45-2019.D34.K7 (pointer_def)
applies_d34_k7(X) :- court_declared_dead(X).
% r2067 BLLD_45-2019.D34.K7 (pointer_def)
applies_d34_k7(X) :- cease_operations(X).
% r2068 BLLD_45-2019.D34.K7 (pointer_def)
applies_d34_k7(X) :- notified_by_provincial_business_registry(X).
% r2069 BLLD_45-2019.D34.K9 (pointer_def)
applies_d34_k9(X) :- unilaterally_terminate_employment_contract(X).
% r2070 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- -assigned_to_agreed_job_and_workplace(X), not blocked(r2070, X).
% r2071 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- -ensured_agreed_working_conditions(X), not blocked(r2071, X).
% r2072 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- -receive_full_wage(X), not blocked(r2072, X).
% r2073 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- -receive_wage_on_time(X), not blocked(r2073, X).
% r2074 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- mistreat_employee(X), not blocked(r2074, X).
% r2075 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- beat(X), not blocked(r2075, X).
% r2076 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- insult(X), not blocked(r2076, X).
% r2077 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- affect_health_dignity_or_honor(X), not blocked(r2077, X).
% r2078 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- forced_labor(X), not blocked(r2078, X).
% r2079 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- sexual_harassment(X), at_workplace(X), not blocked(r2079, X).
% r2080 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- pregnant(X), leave_work(X), not blocked(r2080, X).
% r2081 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- reach_retirement_age(X), not have_other_agreement(X), not blocked(r2081, X).
% r2082 BLLD_45-2019.D35.K1 (pointer_def)
applies_d35(X) :- provide_false_info(X), affect_employment_contract_performance(X), not blocked(r2082, X).
% r2083 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -regularly_complete_work_under_contract(X), determined(X), under_employers_work_evaluation_criteria(X), not blocked(r2083, X).
% r2084 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -working_capacity_recovers(X), treated_12_months_under_indefinite_contract(X), suffer_illness(X), not blocked(r2084, X).
% r2085 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -working_capacity_recovers(X), treated_12_months_under_indefinite_contract(X), suffer_accident(X), not blocked(r2085, X).
% r2086 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -working_capacity_recovers(X), treated_6_months_under_contract_12_to_36_months(X), suffer_illness(X), not blocked(r2086, X).
% r2087 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -working_capacity_recovers(X), treated_6_months_under_contract_12_to_36_months(X), suffer_accident(X), not blocked(r2087, X).
% r2088 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -working_capacity_recovers(X), treated_over_half_contract_term_under_12_months(X), suffer_illness(X), not blocked(r2088, X).
% r2089 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -working_capacity_recovers(X), treated_over_half_contract_term_under_12_months(X), suffer_accident(X), not blocked(r2089, X).
% r2090 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), natural_disaster(X), not blocked(r2090, X).
% r2091 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), fire(X), not blocked(r2091, X).
% r2092 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), dangerous_epidemic(X), not blocked(r2092, X).
% r2093 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), enemy_sabotage(X), not blocked(r2093, X).
% r2094 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), relocate_or_scale_down_at_state_request(X), not blocked(r2094, X).
% r2095 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- -be_present(X), at_workplace(X), after_time_limit(X), not blocked(r2095, X).
% r2096 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- reach_retirement_age(X), not have_other_agreement(X), not blocked(r2096, X).
% r2097 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- arbitrarily_abandon_work(X), -have_justifiable_reason(X), at_least_5_consecutive_working_days(X), not blocked(r2097, X).
% r2098 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- provide_untruthful_info(X), conclude_employment_contract(X), affect_employee_recruitment(X), not blocked(r2098, X).
% r2099 BLLD_45-2019.D36.K1 (pointer_def)
applies_d36(X) :- unilaterally_terminate_employment_contract(X), not blocked(r2099, X).
% r2100 BLLD_45-2019.D36.K1.a (pointer_def)
applies_d36_k1_a(X) :- -regularly_complete_work_under_contract(X), determined(X), under_employers_work_evaluation_criteria(X), not blocked(r2100, X).
% r2101 BLLD_45-2019.D36.K1.b (pointer_def)
applies_d36_k1_b(X) :- -working_capacity_recovers(X), treated_12_months_under_indefinite_contract(X), suffer_illness(X), not blocked(r2101, X).
% r2102 BLLD_45-2019.D36.K1.b (pointer_def)
applies_d36_k1_b(X) :- -working_capacity_recovers(X), treated_12_months_under_indefinite_contract(X), suffer_accident(X), not blocked(r2102, X).
% r2103 BLLD_45-2019.D36.K1.b (pointer_def)
applies_d36_k1_b(X) :- -working_capacity_recovers(X), treated_6_months_under_contract_12_to_36_months(X), suffer_illness(X), not blocked(r2103, X).
% r2104 BLLD_45-2019.D36.K1.b (pointer_def)
applies_d36_k1_b(X) :- -working_capacity_recovers(X), treated_6_months_under_contract_12_to_36_months(X), suffer_accident(X), not blocked(r2104, X).
% r2105 BLLD_45-2019.D36.K1.b (pointer_def)
applies_d36_k1_b(X) :- -working_capacity_recovers(X), treated_over_half_contract_term_under_12_months(X), suffer_illness(X), not blocked(r2105, X).
% r2106 BLLD_45-2019.D36.K1.b (pointer_def)
applies_d36_k1_b(X) :- -working_capacity_recovers(X), treated_over_half_contract_term_under_12_months(X), suffer_accident(X), not blocked(r2106, X).
% r2107 BLLD_45-2019.D36.K1.c (pointer_def)
applies_d36_k1_c(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), natural_disaster(X), not blocked(r2107, X).
% r2108 BLLD_45-2019.D36.K1.c (pointer_def)
applies_d36_k1_c(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), fire(X), not blocked(r2108, X).
% r2109 BLLD_45-2019.D36.K1.c (pointer_def)
applies_d36_k1_c(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), dangerous_epidemic(X), not blocked(r2109, X).
% r2110 BLLD_45-2019.D36.K1.c (pointer_def)
applies_d36_k1_c(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), enemy_sabotage(X), not blocked(r2110, X).
% r2111 BLLD_45-2019.D36.K1.c (pointer_def)
applies_d36_k1_c(X) :- take_all_remedial_measures(X), forced_to_reduce_jobs(X), relocate_or_scale_down_at_state_request(X), not blocked(r2111, X).
% r2112 BLLD_45-2019.D36.K1.d (pointer_def)
applies_d36_k1_d(X) :- -be_present(X), at_workplace(X), after_time_limit(X), not blocked(r2112, X).
% r2113 BLLD_45-2019.D36.K1.dd (pointer_def)
applies_d36_k1_dd(X) :- reach_retirement_age(X), not have_other_agreement(X), not blocked(r2113, X).
% r2114 BLLD_45-2019.D36.K1.e (pointer_def)
applies_d36_k1_e(X) :- arbitrarily_abandon_work(X), -have_justifiable_reason(X), at_least_5_consecutive_working_days(X), not blocked(r2114, X).
% r2115 BLLD_45-2019.D36.K1.g (pointer_def)
applies_d36_k1_g(X) :- provide_untruthful_info(X), conclude_employment_contract(X), affect_employee_recruitment(X), not blocked(r2115, X).
% r2116 BLLD_45-2019.D36.K2 (pointer_def)
applies_d36_k2(X) :- unilaterally_terminate_employment_contract(X).
% r2117 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- change_in_organizational_structure(X).
% r2118 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- reorganize_labor(X).
% r2119 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- change_process_technology_machinery_equipment(X).
% r2120 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- change_product(X).
% r2121 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- change_product_structure(X).
% r2122 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- economic_crisis(X).
% r2123 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- economic_recession(X).
% r2124 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- implement_state_policies_and_laws(X), economic_restructuring(X).
% r2125 BLLD_45-2019.D42.K1 (pointer_def)
applies_d42(X) :- implement_state_policies_and_laws(X), implement_international_commitments(X).
% r2126 BLLD_45-2019.D43.K1 (pointer_def)
applies_d43(X) :- enterprise_restructuring_or_asset_transfer(X), affect_employment_of_many_employees(X).
% r2127 BLLD_45-2019.D43.K1 (pointer_def)
applies_d43(X) :- must_implement_labor_utilization_plan(X).
% r2128 BLLD_45-2019.D43.K1 (pointer_def)
applies_d43(X) :- lay_off(X).
% r2129 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_number_and_list_of_retained_employees(X).
% r2130 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_number_and_list_of_retrained_employees(X).
% r2131 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_number_and_list_of_employees_moved_to_part_time(X).
% r2132 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_number_and_list_of_retiring_employees(X).
% r2133 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_number_and_list_of_terminated_employees(X).
% r2134 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_rights_and_obligations_in_plan_implementation(X).
% r2135 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_measures_and_financial_resources_for_plan(X).
% r2136 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- develop_labor_utilization_plan(X), has_grassroots_employee_representative_org(X).
% r2137 BLLD_45-2019.D44.K1 (pointer_def)
applies_d44(X) :- must_publicly_notify_within_15_days_of_approval(X).
% r2138 BLLD_45-2019.D63.K2.c (pointer_def)
applies_d63_k2_c(X) :- case_arises(X).
% r2139 BLLD_45-2019.D68.K1 (pointer_def)
applies_d68_k1(X) :- reach_minimum_membership_rate_in_enterprise(X).
% r2140 BLLD_45-2019.D68.K2 (pointer_def)
applies_d68_k2(X) :- have_multiple_qualifying_grassroots_rep_orgs(X).
% r2141 BLLD_45-2019.D68.K2 (pointer_def)
applies_d68_k2(X) :- agreed_by_org_entitled_to_request_bargaining(X).
% r2142 BLLD_45-2019.D68.K3 (pointer_def)
applies_d68_k3(X) :- have_multiple_grassroots_employee_rep_orgs(X), -any_organization_meets_regulations(X).
% r2143 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- based_on_consensus(X).
% r2144 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- receive_request_from_multi_enterprise_parties(X).
% r2145 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- decide_council_chairperson(X).
% r2146 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- must_coordinate_bargaining_council_activities(X).
% r2147 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- must_support_parties_collective_bargaining(X).
% r2148 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- appointed_by_each_collective_bargaining_party(X).
% r2149 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- agree_on_number_of_council_reps_of_each_party(X).
% r2150 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- rep_of_provincial_peoples_committee(X).
% r2151 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- at_request_of_parties(X).
% r2152 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- concluded(X).
% r2153 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- as_agreed_by_parties(X).
% r2154 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- prescribe_functions(X).
% r2155 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- prescribe_tasks(X).
% r2156 BLLD_45-2019.D73.K1 (pointer_def)
applies_d73(X) :- prescribe_bargaining_council_activities(X).
% r2157 BLLD_45-2019.D84.K1 (pointer_def)
applies_d84_k1(X) :- covers_over_75_percent_employees_or_enterprises(X).
% r2158 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- must_develop_wage_scales_tables_and_labor_norms(X).
% r2159 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- recruit(X).
% r2160 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- employ_workers(X).
% r2161 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- agree_wage_based_on_job_or_title_in_contract(X).
% r2162 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- pay_wage(X).
% r2163 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- must_average_level_achievable_by_majority_of_workers(X).
% r2164 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- officially_issued(X).
% r2165 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- has_grassroots_employee_representative_org(X), develop_wage_scales_tables_and_labor_norms(X).
% r2166 BLLD_45-2019.D93.K1 (pointer_def)
applies_d93(X) :- at_workplace(X), implemented(X).

blocked(r0003, X) :- foreign_worker(X).
blocked(r0003, X) :- must_meet_conditions(X).
-employee(X) :- person(X), blocked(r0003, X).
blocked(r0004, X) :- foreign_worker(X).
blocked(r0004, X) :- must_meet_conditions(X).
-minimum_working_age_is_15(X) :- employee(X), blocked(r0004, X).
blocked(r0059, X) :- applies_d209(X).
blocked(r0059, X) :- forbidden_strike(X).
blocked(r0059, X) :- may_conduct_procedures(X).
-may_strike(X) :- employee(X), blocked(r0059, X).
blocked(r0074, X) :- -handle_labor_discipline_violation(X).
blocked(r0074, X) :- applies_d122_k4(X).
blocked(r0074, X) :- forbidden_handle_labor_discipline_violation(X).
-may_recruit(X) :- employer(X), blocked(r0074, X).
blocked(r0075, X) :- -handle_labor_discipline_violation(X).
blocked(r0075, X) :- applies_d122_k4(X).
blocked(r0075, X) :- forbidden_handle_labor_discipline_violation(X).
-may_arrange(X) :- employer(X), blocked(r0075, X).
blocked(r0076, X) :- -handle_labor_discipline_violation(X).
blocked(r0076, X) :- applies_d122_k4(X).
blocked(r0076, X) :- forbidden_handle_labor_discipline_violation(X).
-may_manage(X) :- employer(X), blocked(r0076, X).
blocked(r0077, X) :- -handle_labor_discipline_violation(X).
blocked(r0077, X) :- applies_d122_k4(X).
blocked(r0077, X) :- forbidden_handle_labor_discipline_violation(X).
-may_direct(X) :- employer(X), blocked(r0077, X).
blocked(r0078, X) :- -handle_labor_discipline_violation(X).
blocked(r0078, X) :- applies_d122_k4(X).
blocked(r0078, X) :- forbidden_handle_labor_discipline_violation(X).
-may_supervise(X) :- employer(X), blocked(r0078, X).
blocked(r0079, X) :- -handle_labor_discipline_violation(X).
blocked(r0079, X) :- applies_d122_k4(X).
blocked(r0079, X) :- forbidden_handle_labor_discipline_violation(X).
-may_reward(X) :- employer(X), blocked(r0079, X).
blocked(r0080, X) :- -handle_labor_discipline_violation(X).
blocked(r0080, X) :- applies_d122_k4(X).
blocked(r0080, X) :- forbidden_handle_labor_discipline_violation(X).
-may_handle_labor_discipline_violation(X) :- employer(X), blocked(r0080, X).
blocked(r0095, X) :- forbidden_temporarily_close_workplace(X).
-may_temporarily_close_workplace(X) :- employer(X), blocked(r0095, X).
blocked(r0172, X) :- may_enter_into_verbal_employment_contract(X).
-must_concluded_in_writing(X) :- employment_contract(X), blocked(r0172, X).
blocked(r0173, X) :- may_enter_into_verbal_employment_contract(X).
-must_made_in_two_copies(X) :- employment_contract(X), blocked(r0173, X).
blocked(r0174, X) :- may_enter_into_verbal_employment_contract(X).
-retain_one_copy(X) :- employee(X), blocked(r0174, X).
blocked(r0175, X) :- may_enter_into_verbal_employment_contract(X).
-retain_one_copy(X) :- employer(X), blocked(r0175, X).
blocked(r0176, X) :- may_enter_into_verbal_employment_contract(X).
-valid_as_written_employment_contract(X) :- employment_contract(X), blocked(r0176, X).
blocked(r0177, X) :- effective_as_concluded_with_each_employee(X).
blocked(r0177, X) :- may_authorize_employee_in_group(X).
blocked(r0177, X) :- may_conclude_employment_contract(X).
blocked(r0177, X) :- must_accompanied_by_list_specifying_date_of_birth(X).
blocked(r0177, X) :- must_accompanied_by_list_specifying_each_signature(X).
blocked(r0177, X) :- must_accompanied_by_list_specifying_full_name(X).
blocked(r0177, X) :- must_accompanied_by_list_specifying_gender(X).
blocked(r0177, X) :- must_accompanied_by_list_specifying_residence(X).
blocked(r0177, X) :- must_concluded_in_writing(X).
blocked(r0177, X) :- must_enter_into_written_employment_contract(X).
blocked(r0177, X) :- must_enter_written_contract_with_minor_and_legal_rep(X).
-may_enter_into_verbal_employment_contract(X) :- both_parties(X), blocked(r0177, X).
blocked(r0210, X) :- effective_as_concluded_with_each_employee(X).
blocked(r0210, X) :- may_authorize_employee_in_group(X).
blocked(r0210, X) :- may_conclude_employment_contract(X).
blocked(r0210, X) :- must_accompanied_by_list_specifying_date_of_birth(X).
blocked(r0210, X) :- must_accompanied_by_list_specifying_each_signature(X).
blocked(r0210, X) :- must_accompanied_by_list_specifying_full_name(X).
blocked(r0210, X) :- must_accompanied_by_list_specifying_gender(X).
blocked(r0210, X) :- must_accompanied_by_list_specifying_residence(X).
blocked(r0210, X) :- must_concluded_in_writing(X).
-directly_enter_into_employment_contract(X) :- employee(X), blocked(r0210, X).
blocked(r0240, X) :- forbidden_exceed_work_permit_term(X).
blocked(r0240, X) :- may_agree_to_conclude_multiple_definite_term_contracts(X).
blocked(r0240, X) :- must_extend_rep_org_board_member_contract_to_term_end(X).
-may_sign_only_once_more(X) :- both_parties(X), blocked(r0240, X).
blocked(r0241, X) :- forbidden_exceed_work_permit_term(X).
blocked(r0241, X) :- may_agree_to_conclude_multiple_definite_term_contracts(X).
blocked(r0241, X) :- must_extend_rep_org_board_member_contract_to_term_end(X).
-must_enter_into_indefinite_term_employment_contract(X) :- both_parties(X), blocked(r0241, X).
blocked(r0333, X) :- must_extend_rep_org_board_member_contract_to_term_end(X).
-terminate_employment_contract(X) :- blocked(r0333, X).
blocked(r0360, X) :- may_cancel(X).
blocked(r0360, X) :- may_neg_compensate(X).
blocked(r0360, X) :- may_neg_give_advance_notice(X).
-may_unilaterally_terminate_employment_contract(X) :- employee(X), blocked(r0360, X).
blocked(r0361, X) :- may_cancel(X).
blocked(r0361, X) :- may_neg_compensate(X).
blocked(r0361, X) :- may_neg_give_advance_notice(X).
-must_give_advance_notice(X) :- employee(X), blocked(r0361, X).
blocked(r0362, X) :- may_cancel(X).
blocked(r0362, X) :- may_neg_compensate(X).
blocked(r0362, X) :- may_neg_give_advance_notice(X).
-must_at_least_45_days(X) :- employee(X), blocked(r0362, X).
blocked(r0363, X) :- may_cancel(X).
blocked(r0363, X) :- may_neg_compensate(X).
blocked(r0363, X) :- may_neg_give_advance_notice(X).
-must_at_least_30_days(X) :- employee(X), blocked(r0363, X).
blocked(r0364, X) :- may_cancel(X).
blocked(r0364, X) :- may_neg_compensate(X).
blocked(r0364, X) :- may_neg_give_advance_notice(X).
-must_notify_at_least_3_working_days_in_advance(X) :- employee(X), blocked(r0364, X).
blocked(r0365, X) :- may_cancel(X).
blocked(r0365, X) :- may_neg_compensate(X).
blocked(r0365, X) :- may_neg_give_advance_notice(X).
-implemented(X) :- advance_notice_period(X), blocked(r0365, X).
blocked(r0366, X) :- applies_d29_k1(X).
blocked(r0366, X) :- forbidden_exceed_60_cumulative_workdays_in_year(X).
blocked(r0366, X) :- may_implemented(X).
blocked(r0366, X) :- may_temporarily_transfer_to_other_work(X).
blocked(r0366, X) :- must_assign_work_suitable_to_health_and_gender(X).
blocked(r0366, X) :- must_at_least_85_percent_of_former_job_wage(X).
blocked(r0366, X) :- must_at_least_minimum_wage(X).
blocked(r0366, X) :- must_clearly_notify_temporary_period(X).
blocked(r0366, X) :- must_notify_at_least_3_working_days_in_advance(X).
blocked(r0366, X) :- must_pay_work_stoppage_wage(X).
blocked(r0366, X) :- receive_wage(X).
blocked(r0366, X) :- retain_former_job_wage(X).
blocked(r0366, X) :- specify_cases_of_transfer_for_business_needs(X).
-may_unilaterally_terminate_without_advance_notice(X) :- employee(X), blocked(r0366, X).
blocked(r0367, X) :- applies_d29_k1(X).
blocked(r0367, X) :- forbidden_exceed_60_cumulative_workdays_in_year(X).
blocked(r0367, X) :- may_implemented(X).
blocked(r0367, X) :- may_temporarily_transfer_to_other_work(X).
blocked(r0367, X) :- must_assign_work_suitable_to_health_and_gender(X).
blocked(r0367, X) :- must_at_least_85_percent_of_former_job_wage(X).
blocked(r0367, X) :- must_at_least_minimum_wage(X).
blocked(r0367, X) :- must_clearly_notify_temporary_period(X).
blocked(r0367, X) :- must_notify_at_least_3_working_days_in_advance(X).
blocked(r0367, X) :- must_pay_work_stoppage_wage(X).
blocked(r0367, X) :- receive_wage(X).
blocked(r0367, X) :- retain_former_job_wage(X).
blocked(r0367, X) :- specify_cases_of_transfer_for_business_needs(X).
-may_unilaterally_terminate_without_advance_notice(X) :- employee(X), blocked(r0367, X).
blocked(r0368, X) :- forbidden_delay_over_30_days(X).
blocked(r0368, X) :- must_compensate_interest_on_late_wage_payment(X).
-may_unilaterally_terminate_without_advance_notice(X) :- employee(X), blocked(r0368, X).
blocked(r0369, X) :- forbidden_delay_over_30_days(X).
blocked(r0369, X) :- must_compensate_interest_on_late_wage_payment(X).
-may_unilaterally_terminate_without_advance_notice(X) :- employee(X), blocked(r0369, X).
blocked(r0379, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0379, X).
blocked(r0380, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0380, X).
blocked(r0381, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0381, X).
blocked(r0382, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0382, X).
blocked(r0383, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0383, X).
blocked(r0384, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0384, X).
blocked(r0385, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0385, X).
blocked(r0386, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0386, X).
blocked(r0387, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0387, X).
blocked(r0388, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0388, X).
blocked(r0389, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0389, X).
blocked(r0390, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0390, X).
blocked(r0391, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0391, X).
blocked(r0392, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0392, X).
blocked(r0393, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0393, X).
blocked(r0394, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-may_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0394, X).
blocked(r0395, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-consider(X) :- employer(X), blocked(r0395, X).
blocked(r0396, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-continue_entering_into_employment_contract(X) :- employer(X), blocked(r0396, X).
blocked(r0397, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-issue_work_completion_assessment_regulations(X) :- employer(X), blocked(r0397, X).
blocked(r0398, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-must_consult_grassroots_employee_representative_org(X) :- employer(X), blocked(r0398, X).
blocked(r0426, X) :- applies_d36_k1_b(X).
blocked(r0426, X) :- may_unilaterally_terminate_employment_contract(X).
-forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0426, X).
blocked(r0427, X) :- applies_d36_k1_b(X).
blocked(r0427, X) :- may_unilaterally_terminate_employment_contract(X).
-forbidden_unilaterally_terminate_employment_contract(X) :- employer(X), blocked(r0427, X).
blocked(r0486, X) :- applies_d34_k4(X).
blocked(r0486, X) :- applies_d34_k6(X).
blocked(r0486, X) :- applies_d34_k7(X).
blocked(r0486, X) :- terminate_employment_contract(X).
-must_notify_in_writing_of_contract_termination(X) :- employer(X), blocked(r0486, X).
blocked(r0489, X) :- applies_d36_k1_e(X).
blocked(r0489, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0489, X).
blocked(r0490, X) :- applies_d36_k1_e(X).
blocked(r0490, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0490, X).
blocked(r0491, X) :- applies_d36_k1_e(X).
blocked(r0491, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0491, X).
blocked(r0492, X) :- applies_d36_k1_e(X).
blocked(r0492, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0492, X).
blocked(r0493, X) :- applies_d36_k1_e(X).
blocked(r0493, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0493, X).
blocked(r0494, X) :- applies_d36_k1_e(X).
blocked(r0494, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0494, X).
blocked(r0495, X) :- applies_d36_k1_e(X).
blocked(r0495, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0495, X).
blocked(r0496, X) :- applies_d36_k1_e(X).
blocked(r0496, X) :- may_unilaterally_terminate_employment_contract(X).
-must_pay_severance_allowance_for_at_least_12_months(X) :- employer(X), blocked(r0496, X).
blocked(r0497, X) :- applies_d36_k1_e(X).
blocked(r0497, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0497, X).
blocked(r0498, X) :- applies_d36_k1_e(X).
blocked(r0498, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0498, X).
blocked(r0499, X) :- applies_d36_k1_e(X).
blocked(r0499, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0499, X).
blocked(r0500, X) :- applies_d36_k1_e(X).
blocked(r0500, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0500, X).
blocked(r0501, X) :- applies_d36_k1_e(X).
blocked(r0501, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0501, X).
blocked(r0502, X) :- applies_d36_k1_e(X).
blocked(r0502, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0502, X).
blocked(r0503, X) :- applies_d36_k1_e(X).
blocked(r0503, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0503, X).
blocked(r0504, X) :- applies_d36_k1_e(X).
blocked(r0504, X) :- may_unilaterally_terminate_employment_contract(X).
-receive_half_month_salary_per_working_year(X) :- employee(X), blocked(r0504, X).
blocked(r0797, X) :- applies_d84_k1(X).
blocked(r0797, X) :- request_competent_agency_to_expand_cba_scope(X).
-may_join_sectoral_collective_agreement(X) :- enterprise(X), blocked(r0797, X).
blocked(r0798, X) :- applies_d84_k1(X).
blocked(r0798, X) :- request_competent_agency_to_expand_cba_scope(X).
-may_join_multi_enterprise_collective_agreement(X) :- enterprise(X), blocked(r0798, X).
blocked(r1628, X) :- consists_of_only_one_selected_arbitrator(X).
blocked(r1628, X) :- settle_labor_dispute(X).
-work_on_collective_principle(X) :- labor_arbitration_tribunal(X), blocked(r1628, X).
blocked(r1629, X) :- consists_of_only_one_selected_arbitrator(X).
blocked(r1629, X) :- settle_labor_dispute(X).
-decide_by_majority(X) :- labor_arbitration_tribunal(X), blocked(r1629, X).
blocked(r1631, X) :- may_request_court_settlement(X).
-may_request_labor_arbitration_council_settlement(X) :- disputing_parties(X), blocked(r1631, X).
blocked(r1632, X) :- may_request_court_settlement(X).
-forbidden_simultaneously_request_court_settlement(X) :- parties(X), blocked(r1632, X).
blocked(r1671, X) :- applies_d209(X).
-forbidden_strike(X) :- employee_representative_organization(X), blocked(r1671, X).
blocked(r1672, X) :- applies_d209(X).
blocked(r1672, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- disputing_employee_representative_org(X), blocked(r1672, X).
blocked(r1673, X) :- applies_d209(X).
blocked(r1673, X) :- forbidden_strike(X).
-may_strike(X) :- disputing_employee_representative_org(X), blocked(r1673, X).
blocked(r1674, X) :- applies_d209(X).
blocked(r1674, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- disputing_employee_representative_org(X), blocked(r1674, X).
blocked(r1675, X) :- applies_d209(X).
blocked(r1675, X) :- forbidden_strike(X).
-may_strike(X) :- disputing_employee_representative_org(X), blocked(r1675, X).
blocked(r1676, X) :- applies_d209(X).
blocked(r1676, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- disputing_employee_representative_org(X), blocked(r1676, X).
blocked(r1677, X) :- applies_d209(X).
blocked(r1677, X) :- forbidden_strike(X).
-may_strike(X) :- disputing_employee_representative_org(X), blocked(r1677, X).
blocked(r1680, X) :- applies_d209(X).
blocked(r1680, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), blocked(r1680, X).
blocked(r1681, X) :- applies_d209(X).
blocked(r1681, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), blocked(r1681, X).
blocked(r1682, X) :- applies_d209(X).
blocked(r1682, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), blocked(r1682, X).
blocked(r1683, X) :- applies_d209(X).
blocked(r1683, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), blocked(r1683, X).
blocked(r1684, X) :- applies_d209(X).
blocked(r1684, X) :- forbidden_strike(X).
-may_conduct_procedures(X) :- interest_dispute_employee_rep_org(X), blocked(r1684, X).
blocked(r1685, X) :- applies_d209(X).
blocked(r1685, X) :- forbidden_strike(X).
-may_strike(X) :- interest_dispute_employee_rep_org(X), blocked(r1685, X).
blocked(r1686, X) :- applies_d209(X).
blocked(r1686, X) :- forbidden_strike(X).
-may_strike(X) :- interest_dispute_employee_rep_org(X), blocked(r1686, X).
blocked(r1687, X) :- applies_d209(X).
blocked(r1687, X) :- forbidden_strike(X).
-may_strike(X) :- interest_dispute_employee_rep_org(X), blocked(r1687, X).
blocked(r1688, X) :- applies_d209(X).
blocked(r1688, X) :- forbidden_strike(X).
-may_strike(X) :- interest_dispute_employee_rep_org(X), blocked(r1688, X).
blocked(r1689, X) :- applies_d209(X).
blocked(r1689, X) :- forbidden_strike(X).
-may_strike(X) :- interest_dispute_employee_rep_org(X), blocked(r1689, X).
blocked(r1982, X) :- may_request_court_settlement(X).
-applies_d189(X) :- blocked(r1982, X).
blocked(r1983, X) :- may_request_court_settlement(X).
-applies_d189(X) :- blocked(r1983, X).
blocked(r1984, X) :- may_request_court_settlement(X).
-applies_d189(X) :- blocked(r1984, X).
blocked(r1985, X) :- may_request_court_settlement(X).
-applies_d189(X) :- blocked(r1985, X).
blocked(r1986, X) :- may_request_court_settlement(X).
-applies_d189(X) :- blocked(r1986, X).
blocked(r1987, X) :- may_request_court_settlement(X).
-applies_d189(X) :- blocked(r1987, X).
blocked(r1988, X) :- may_request_court_settlement(X).
-applies_d189(X) :- blocked(r1988, X).
blocked(r1989, X) :- may_request_court_settlement(X).
-applies_d189_k1(X) :- blocked(r1989, X).
blocked(r1990, X) :- may_request_court_settlement(X).
-applies_d189_k1(X) :- blocked(r1990, X).
blocked(r2028, X) :- applies_d209(X).
blocked(r2028, X) :- forbidden_strike(X).
-applies_d199(X) :- blocked(r2028, X).
blocked(r2029, X) :- applies_d209(X).
blocked(r2029, X) :- forbidden_strike(X).
-applies_d199(X) :- blocked(r2029, X).
blocked(r2030, X) :- applies_d209(X).
blocked(r2030, X) :- forbidden_strike(X).
-applies_d199(X) :- blocked(r2030, X).
blocked(r2031, X) :- applies_d209(X).
blocked(r2031, X) :- forbidden_strike(X).
-applies_d199(X) :- blocked(r2031, X).
blocked(r2032, X) :- applies_d209(X).
blocked(r2032, X) :- forbidden_strike(X).
-applies_d199(X) :- blocked(r2032, X).
blocked(r2050, X) :- must_extend_rep_org_board_member_contract_to_term_end(X).
-applies_d34_k1(X) :- blocked(r2050, X).
blocked(r2070, X) :- may_cancel(X).
blocked(r2070, X) :- may_neg_compensate(X).
blocked(r2070, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2070, X).
blocked(r2071, X) :- may_cancel(X).
blocked(r2071, X) :- may_neg_compensate(X).
blocked(r2071, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2071, X).
blocked(r2072, X) :- may_cancel(X).
blocked(r2072, X) :- may_neg_compensate(X).
blocked(r2072, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2072, X).
blocked(r2073, X) :- may_cancel(X).
blocked(r2073, X) :- may_neg_compensate(X).
blocked(r2073, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2073, X).
blocked(r2074, X) :- may_cancel(X).
blocked(r2074, X) :- may_neg_compensate(X).
blocked(r2074, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2074, X).
blocked(r2075, X) :- may_cancel(X).
blocked(r2075, X) :- may_neg_compensate(X).
blocked(r2075, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2075, X).
blocked(r2076, X) :- may_cancel(X).
blocked(r2076, X) :- may_neg_compensate(X).
blocked(r2076, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2076, X).
blocked(r2077, X) :- may_cancel(X).
blocked(r2077, X) :- may_neg_compensate(X).
blocked(r2077, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2077, X).
blocked(r2078, X) :- may_cancel(X).
blocked(r2078, X) :- may_neg_compensate(X).
blocked(r2078, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2078, X).
blocked(r2079, X) :- may_cancel(X).
blocked(r2079, X) :- may_neg_compensate(X).
blocked(r2079, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2079, X).
blocked(r2080, X) :- may_cancel(X).
blocked(r2080, X) :- may_neg_compensate(X).
blocked(r2080, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2080, X).
blocked(r2081, X) :- may_cancel(X).
blocked(r2081, X) :- may_neg_compensate(X).
blocked(r2081, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2081, X).
blocked(r2082, X) :- may_cancel(X).
blocked(r2082, X) :- may_neg_compensate(X).
blocked(r2082, X) :- may_neg_give_advance_notice(X).
-applies_d35(X) :- blocked(r2082, X).
blocked(r2083, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2083, X).
blocked(r2084, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2084, X).
blocked(r2085, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2085, X).
blocked(r2086, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2086, X).
blocked(r2087, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2087, X).
blocked(r2088, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2088, X).
blocked(r2089, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2089, X).
blocked(r2090, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2090, X).
blocked(r2091, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2091, X).
blocked(r2092, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2092, X).
blocked(r2093, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2093, X).
blocked(r2094, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2094, X).
blocked(r2095, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2095, X).
blocked(r2096, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2096, X).
blocked(r2097, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2097, X).
blocked(r2098, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2098, X).
blocked(r2099, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36(X) :- blocked(r2099, X).
blocked(r2100, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_a(X) :- blocked(r2100, X).
blocked(r2101, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_b(X) :- blocked(r2101, X).
blocked(r2102, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_b(X) :- blocked(r2102, X).
blocked(r2103, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_b(X) :- blocked(r2103, X).
blocked(r2104, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_b(X) :- blocked(r2104, X).
blocked(r2105, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_b(X) :- blocked(r2105, X).
blocked(r2106, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_b(X) :- blocked(r2106, X).
blocked(r2107, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_c(X) :- blocked(r2107, X).
blocked(r2108, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_c(X) :- blocked(r2108, X).
blocked(r2109, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_c(X) :- blocked(r2109, X).
blocked(r2110, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_c(X) :- blocked(r2110, X).
blocked(r2111, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_c(X) :- blocked(r2111, X).
blocked(r2112, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_d(X) :- blocked(r2112, X).
blocked(r2113, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_dd(X) :- blocked(r2113, X).
blocked(r2114, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_e(X) :- blocked(r2114, X).
blocked(r2115, X) :- forbidden_unilaterally_terminate_employment_contract(X).
-applies_d36_k1_g(X) :- blocked(r2115, X).
