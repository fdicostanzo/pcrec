# aggregation census at T (537d1af22), before reading the note

Script: census.py (regex shapes) + grep cross-check (g1/g2) + inline-struct merge; file vs function-local by indentation. Roots src/ memfn/src/ cli/ lib/, *.c *.h *.def.
Excluded: non-const non-static function-local initialised arrays (scratch buffers), two `const char *c[N]` scratch in ks_measures.c, emit_dfa.c always_built[3].

## Counts per shape
        304 static,const,unsized,file
         51 static,const,sized,file
         27 anon,file
         25 nonstatic,const,unsized,fnlocal
         24 static,const,unsized,fnlocal
         19 nonstatic,const,sized,fnlocal
         14 inline,file
         11 static,const,sized,fnlocal
          7 inline,fnlocal
          5 static,mut,sized,file
          3 static,const,sized,2d,file
          3 nonstatic,const,unsized,file
          2 nonstatic,const,sized,file

Total declared arrays: 495 (file-scope 409, function-local 86; of the local ones 42 static/inline, 44 non-static const)
.def X-macro tables: 19
DELEG_SITE rows: 12 (PRE OFS VMRUN PF STAY EDGE VMSPAN VMSTRIDE MLINE N7 COVER LMHIT)
MF_H_* values: 7 (ADVANCE ASSIGN BOOL ON_CAND ON_DIFF ON_MISS RETURN)
File-scope static const singletons (`static const Type name = {`): 10
Row-prefix families: PCREC_FIRST_ROW (core/internal.h:461; 15 uses); DfaCand (gen/emit_dfa.c:4062)

## List (file<TAB>line<TAB>name<TAB>type<TAB>shape)
```
cli/main.c	132	cell	char	nonstatic,const,sized,fnlocal
cli/main.c	142	get	char	nonstatic,const,sized,fnlocal
cli/main.c	144	want	char	static,const,sized,fnlocal
cli/main.c	236	raise_only_limits	RaiseOnlyLimit	static,const,unsized,file
memfn/src/compose.c	135	arms	arm	static,const,unsized,file
memfn/src/compose.c	1621	kit_levers	struct{anon}	anon,file
memfn/src/finder.c	69	ff_name	char	static,const,unsized,file
memfn/src/finder.c	86	fb_name	char	static,const,unsized,file
memfn/src/finder.c	193	use_none	gate_use	static,const,unsized,file
memfn/src/finder.c	194	use_kind	gate_use	static,const,unsized,file
memfn/src/finder.c	252	fd_rows	fd_row	static,const,unsized,file
memfn/src/finder.c	358	fd_named_id	char	static,const,unsized,file
memfn/src/formhash.c	58	kept	char	static,const,unsized,file
memfn/src/formhash.c	317	DIGITS	char	static,const,unsized,file
memfn/src/formhash.c	318	WORD	char	static,const,unsized,file
memfn/src/formhash.c	320	entries	mf_form_entry	static,const,unsized,file
memfn/src/formhash.c	369	shapes	mf_form_shape	static,const,unsized,file
memfn/src/gate.c	226	stmt_keywords	char	static,const,unsized,file
memfn/src/gate.c	674	mf_miss_n	char	nonstatic,const,unsized,file
memfn/src/gate.c	773	fields	field_row	static,const,sized,file
memfn/src/gate.c	839	class_names	char	static,const,sized,file
memfn/src/generic.c	628	param_decl	char	static,const,unsized,file
memfn/src/generic.c	652	pname	char	nonstatic,const,unsized,fnlocal
memfn/src/generic.c	676	arg	char	nonstatic,const,unsized,fnlocal
memfn/src/generic.c	677	hook	char	nonstatic,const,unsized,fnlocal
memfn/src/generic.c	773	generic_uses	gate_use	static,const,unsized,file
memfn/src/levels.c	16	level_table	mf_level	static,const,unsized,file
memfn/src/mismatch.c	128	need	char	nonstatic,const,unsized,fnlocal
memfn/src/mismatch.c	129	have	char	nonstatic,const,unsized,fnlocal
memfn/src/mismatch.c	166	hooks	char	nonstatic,const,unsized,fnlocal
memfn/src/mismatch.c	226	inplace_uses	gate_use	static,const,unsized,file
memfn/src/ofsskip.c	319	hit	char	nonstatic,const,sized,fnlocal
memfn/src/ofsskip.c	374	m	int	nonstatic,const,sized,fnlocal
memfn/src/ofsskip.c	496	fn_rows	fn_row	static,const,unsized,file
memfn/src/ofsskip.c	998	ofsskip_uses	gate_use	static,const,unsized,file
memfn/src/options.c	17	opt_table	mf_option	static,const,unsized,file
memfn/src/pffind.c	396	pf_memchr_uses	gate_use	static,const,unsized,file
memfn/src/pffind.c	402	pf_memchr_bounded_uses	gate_use	static,const,unsized,file
memfn/src/pffind.c	408	pf_walk_uses	gate_use	static,const,unsized,file
memfn/src/pffind.c	510	pf_memchr_back_uses	gate_use	static,const,unsized,file
memfn/src/precheck.c	419	precheck_uses	gate_use	static,const,unsized,file
memfn/src/precheck.c	425	precheck_assign_uses	gate_use	static,const,unsized,file
memfn/src/presence.c	217	run_modes	struct{anon}	anon,file
memfn/src/runcmp.c	108	rows	rc_row	static,const,unsized,file
memfn/src/runcmp.c	546	runcmp_uses	gate_use	static,const,unsized,file
memfn/src/runcmp.c	620	rc_uses	gate_use	static,const,unsized,file
memfn/src/targets.c	32	family_table	mf_family	static,const,sized,file
memfn/src/targets.c	45	target_table	mf_target	static,const,unsized,file
memfn/src/targets.c	59	target_names	char	static,const,unsized,file
memfn/src/targets.c	66	family_names	char	static,const,unsized,file
memfn/src/targets.c	86	family_c_table	mf_family_c	static,const,sized,file
memfn/src/targets.c	110	target_c_table	mf_target_c	static,const,sized,file
memfn/src/vany.c	96	ops_of	vany_ops	static,const,sized,file
memfn/src/vrun.c	182	ops_of	vrun_ops	static,const,sized,file
memfn/src/vrun.c	409	vrun_over	char	static,const,unsized,file
memfn/src/vrun.c	410	vrun_w32_rungs	char	static,const,unsized,file
memfn/src/vrun.c	411	vrun_no_rungs	char	static,const,unsized,file
memfn/src/vrun.c	548	mfind_simd	mfind_lv	static,const,sized,file
memfn/src/vrun.c	688	mfind_over	char	static,const,unsized,file
memfn/src/vrun.c	689	mfind_w32_rungs	char	static,const,unsized,file
memfn/src/vrun.c	770	vrun_uses	gate_use	static,const,unsized,file
memfn/src/window.c	83	wf_ties	struct{anon}	anon,file
memfn/src/window.c	791	use_entry	gate_use	static,const,unsized,file
memfn/src/window.c	792	use_nothing	gate_use	static,const,unsized,file
memfn/src/window.c	819	wf_arows	wf_arow	static,const,unsized,file
memfn/src/window.c	873	use_alts	gate_use	static,const,unsized,file
memfn/src/window.c	886	wf_mrows	struct{anon}	anon,file
memfn/src/window.c	1174	wf_crows	struct{anon}	anon,file
memfn/src/window.c	1848	use_e_none	gate_use	static,const,unsized,file
memfn/src/window.c	1872	wf_erows	struct{anon}	anon,file
memfn/src/window.c	1993	wf_spanrows	struct{anon}	anon,file
memfn/src/window.c	2306	ren_skel	ren_skel_row	static,const,unsized,file
memfn/src/window.c	2349	ren_search	ren_search_row	static,const,unsized,file
memfn/src/window.c	2395	ren_stream	ren_stream_row	static,const,unsized,file
memfn/src/window.c	2421	ren_check	ren_check_row	static,const,unsized,file
memfn/src/window.c	2447	ren_fused	ren_fused_row	static,const,unsized,file
memfn/src/window.c	2464	wf_support	wf_support_row	static,const,unsized,file
memfn/src/window.c	2502	wf_srows	struct{anon}	anon,file
memfn/src/window.c	2567	names	char	static,const,unsized,fnlocal
memfn/src/window.c	2852	wf_wsearch	uint8_t	static,const,unsized,file
memfn/src/window.c	3025	nop_decl_rows	arm	static,const,unsized,file
memfn/src/window.c	3966	wf_param_decl	char	static,const,unsized,file
memfn/src/window.c	3990	pname	char	nonstatic,const,unsized,fnlocal
memfn/src/window.c	4020	arg	char	nonstatic,const,unsized,fnlocal
memfn/src/window.c	4021	hook	char	nonstatic,const,unsized,fnlocal
memfn/src/window.c	4611	wf_floor_uses	gate_use	static,const,unsized,file
memfn/src/window.c	4645	wf_find_uses	gate_use	static,const,unsized,file
src/core/compile.c	177	fam	char	static,const,unsized,fnlocal
src/core/compile.c	193	ns_subst_families	char	static,const,unsized,file
src/core/compile.c	210	ns_reserved	NsReserve	static,const,unsized,file
src/core/compile.c	668	SIZE_TERM_LADDER	int	static,const,unsized,file
src/core/compile.c	1373	fit_rungs	FitRung	static,const,unsized,file
src/core/compile.c	1680	pflw_rows	PflwRow	static,const,unsized,file
src/core/compile.c	1733	st_whys	StWhy	static,const,unsized,file
src/core/compile.c	1948	fb_axes	char	static,const,unsized,fnlocal
src/core/compile.c	2093	fit_trace_label_names	char	static,const,sized,file
src/core/compile.c	3079	hooks	PcrecComposeFn	nonstatic,const,unsized,fnlocal
src/core/compile.c	3649	bufs	StrBuf	nonstatic,const,unsized,fnlocal
src/core/compound.c	32	part_engine	int	static,const,unsized,file
src/core/compound.c	147	split_parts	CompPart	static,const,unsized,file
src/core/compound.c	230	a1_reads	CompRead	static,const,unsized,file
src/core/compound.c	290	split_conj	CompConj	static,const,unsized,file
src/core/compound.c	305	compound_rows	CompRow	static,const,unsized,file
src/core/compound.c	339	compound_place	CompPlace	static,const,unsized,file
src/core/compound.c	364	comb_types	struct{anon}	anon,file
src/core/findings.c	180	find_derivs	PcrecFindDeriv	static,const,unsized,file
src/core/findings.c	475	find_queries	struct{anon}	anon,file
src/core/findings.c	530	find_kind_rows	struct{anon}	anon,file
src/core/fold.c	68	pcrec_ascii_fold	char	nonstatic,const,sized,file
src/core/frame.c	245	unwind_rows	UnwindRow	static,const,sized,file
src/core/frame.c	267	frame_receives	FrameAct	static,const,sized,2d,file
src/core/ks_measures.c	38	meas_derivations	char	static,const,unsized,file
src/core/ks_measures.c	42	meas_owners	char	static,const,unsized,file
src/core/ks_measures.c	43	meas_tiers	char	static,const,unsized,file
src/core/ks_measures.c	45	meas_sections	char	static,const,unsized,file
src/core/ks_measures.c	48	meas_derived	char	static,const,unsized,file
src/core/ks_measures.c	71	meas_hdr_names	char	static,const,sized,file
src/core/ks_measures.c	76	meas_hdr_req	bool	static,const,sized,file
src/core/ks_measures.c	82	card_cols	char	static,const,unsized,file
src/core/ks_measures.c	83	row_cols	char	static,const,unsized,file
src/core/ks_measures.c	84	cell_cols	char	static,const,unsized,file
src/core/ks_measures.c	85	cell_cols1	char	static,const,unsized,file
src/core/ks_measures.c	86	member_cols	char	static,const,unsized,file
src/core/ks_measures.c	93	row_fields	char	static,const,sized,file
src/core/ks_measures.c	287	meas_formats	MeasFormat	static,const,sized,file
src/core/ks_measures.c	696	kv	char	static,const,unsized,fnlocal
src/core/ks_measures.c	738	sdf	char	static,const,unsized,fnlocal
src/core/ks_measures.c	739	item	char	static,const,unsized,fnlocal
src/core/ksrc.c	194	tag	char	static,const,unsized,fnlocal
src/core/ksrc.c	446	ks_views	struct{anon}	anon,file
src/core/ksrc.c	474	tag	char	static,const,unsized,fnlocal
src/core/ksrc_kinds.c	19	pcrec_ks_kinds	KsKind	nonstatic,const,unsized,file
src/core/limits.c	47	has_lever	bool	static,const,sized,file
src/core/limits.c	55	limit_name	char	static,const,sized,file
src/core/limits.c	73	limit_reads	LimitRead	static,const,sized,file
src/core/measures.c	58	meas_class_idk	char	static,const,unsized,file
src/core/sb.c	118	kw	char	static,const,unsized,fnlocal
src/core/sb.c	364	hex	char	static,const,unsized,fnlocal
src/core/sb.c	573	ctext_rows	struct{anon}	anon,file
src/core/sb.c	592	ctext_num	char	static,const,unsized,file
src/core/tune.c	74	TUNE_TABLE	PcrecTuneRow	static,const,sized,file
src/core/tune.c	184	VM_ENTRY_NAMES	char	static,const,unsized,file
src/dump/axes_dump.c	107	AXIS_DESC	AxisDesc	static,const,unsized,file
src/dump/axes_dump.c	291	cells	char	nonstatic,const,unsized,fnlocal
src/dump/axes_dump.c	1031	cells	char	nonstatic,const,unsized,fnlocal
src/dump/axes_dump.c	1044	pl_classes	PlWord	static,const,unsized,file
src/dump/axes_dump.c	1048	pl_values	PlWord	static,const,unsized,file
src/dump/axes_dump.c	1052	pl_ranks	PlWord	static,const,unsized,file
src/dump/axes_dump.c	1072	cells	char	nonstatic,const,unsized,fnlocal
src/dump/axes_dump.c	1121	cells	char	nonstatic,const,unsized,fnlocal
src/dump/callouts_dump.c	23	lc_cols	char	static,const,unsized,file
src/dump/callouts_dump.c	51	hex	char	static,const,unsized,fnlocal
src/dump/callouts_dump.c	101	cells	char	nonstatic,const,sized,fnlocal
src/dump/cpu_targets_dump.c	34	cells	char	nonstatic,const,unsized,fnlocal
src/dump/cpu_targets_dump.c	40	cells	char	nonstatic,const,unsized,fnlocal
src/dump/facts_dump.c	47	fd_name	char	static,const,sized,file
src/dump/facts_dump.c	51	fd_epoch	int	static,const,sized,file
src/dump/facts_dump.c	55	fd_kind	PfKind	static,const,sized,file
src/dump/facts_dump.c	59	fd_owner	char	static,const,sized,file
src/dump/findings_dump.c	40	FIND_KINDS	char	static,const,unsized,file
src/dump/findings_dump.c	194	decl_cols	char	static,const,unsized,fnlocal
src/dump/findings_dump.c	196	prov_cols	char	static,const,unsized,fnlocal
src/dump/findings_dump.c	202	freq_cols	char	static,const,unsized,fnlocal
src/dump/findings_dump.c	211	cells	char	nonstatic,const,sized,fnlocal
src/dump/findings_dump.c	220	cells	char	nonstatic,const,sized,fnlocal
src/dump/findings_dump.c	254	cells	char	nonstatic,const,sized,fnlocal
src/dump/findings_dump.c	262	cols	char	static,const,unsized,fnlocal
src/dump/findings_dump.c	312	cells	char	nonstatic,const,unsized,fnlocal
src/dump/findings_dump.c	323	CHAIN_COLS	char	static,const,unsized,file
src/dump/findings_dump.c	325	RES_COLS	char	static,const,unsized,file
src/dump/findings_dump.c	414	tcols	char	static,const,unsized,fnlocal
src/dump/findings_dump.c	416	ccols	char	static,const,unsized,fnlocal
src/dump/findings_dump.c	418	rcols	char	static,const,unsized,fnlocal
src/dump/limits_dump.c	73	cells	char	nonstatic,const,unsized,fnlocal
src/dump/measures_dump.c	28	cols	char	static,const,unsized,fnlocal
src/dump/measures_dump.c	49	cells	char	nonstatic,const,unsized,fnlocal
src/dump/schema_dump.c	63	g_surface	SurfaceRow	static,const,unsized,file
src/dump/schema_dump.c	143	cells	char	nonstatic,const,unsized,fnlocal
src/dump/schema_dump.c	168	cells	char	nonstatic,const,unsized,fnlocal
src/dump/syntax_dump.c	36	flavour_names	MaskName	static,const,unsized,file
src/dump/syntax_dump.c	45	want_names	char	static,const,unsized,file
src/dump/syntax_dump.c	47	engine_names	MaskName	static,const,unsized,file
src/dump/syntax_dump.c	50	flag_names	MaskName	static,const,unsized,file
src/dump/syntax_dump.c	245	all_kinds	RegKind	static,const,unsized,file
src/enc/enc.c	23	enc_table	PcrecEnc	static,const,unsized,file
src/enc/enc.c	123	enc_latin1_fold_table_sym	char	static,const,unsized,file
src/enc/enc.c	617	f	min_o	static,const,sized,fnlocal
src/enc/enc_byte.c	22	decls_byte_doc	char	static,const,unsized,file
src/enc/enc_byte.c	42	decls_byte	char	static,const,unsized,file
src/enc/enc_byte.c	49	defs_byte_doc	char	static,const,unsized,file
src/enc/enc_byte.c	53	defs_byte	char	static,const,unsized,file
src/enc/enc_byte.c	110	decls_bref_doc	char	static,const,unsized,file
src/enc/enc_byte.c	148	defs_bref_doc	char	static,const,unsized,file
src/enc/enc_byte.c	152	defs_bref	char	static,const,unsized,file
src/enc/enc_byte.c	161	decls_bref_ci_doc	char	static,const,unsized,file
src/enc/enc_byte.c	174	defs_bref_ci_doc	char	static,const,unsized,file
src/enc/enc_byte.c	179	defs_bref_ci	char	static,const,unsized,file
src/enc/enc_byte.c	223	decls_back_step_doc	char	static,const,unsized,file
src/enc/enc_byte.c	242	defs_back_step_doc	char	static,const,unsized,file
src/enc/enc_byte.c	246	defs_back_step	char	static,const,unsized,file
src/enc/enc_byte.c	259	decls_fwd_step_doc	char	static,const,unsized,file
src/enc/enc_byte.c	273	defs_fwd_step_doc	char	static,const,unsized,file
src/enc/enc_byte.c	277	defs_fwd_step	char	static,const,unsized,file
src/enc/enc_byte.c	291	decls_valid_upto_doc	char	static,const,unsized,file
src/enc/enc_byte.c	305	decls_valid_upto	char	static,const,unsized,file
src/enc/enc_byte.c	308	defs_valid_upto	char	static,const,unsized,file
src/enc/enc_byte.c	315	defs_bref_ci_ucp_doc	char	static,const,unsized,file
src/enc/enc_byte.c	322	defs_bref_ci_ucp	char	static,const,unsized,file
src/enc/enc_byte.c	353	span_on_diff	char	static,const,unsized,file
src/enc/enc_byte.c	355	sites_byte	PcrecEncSite	static,const,unsized,file
src/enc/enc_byte.c	364	entries_byte	PcrecEncEntry	static,const,unsized,file
src/enc/enc_byte.c	411	advance_byte	char	static,const,unsized,file
src/enc/enc_utf8.c	32	u8_decls_next_pos_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	53	u8_decls_next_pos	char	static,const,unsized,file
src/enc/enc_utf8.c	56	u8_defs_next_pos_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	62	u8_defs_next_pos	char	static,const,unsized,file
src/enc/enc_utf8.c	92	u8_decls_bref_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	121	u8_defs_bref_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	125	u8_defs_bref	char	static,const,unsized,file
src/enc/enc_utf8.c	134	u8_decls_bref_ci_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	151	u8_defs_bref_ci_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	163	u8_defs_bref_ci	char	static,const,unsized,file
src/enc/enc_utf8.c	224	u8_defs_decode_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	233	u8_defs_decode	char	static,const,unsized,file
src/enc/enc_utf8.c	264	u8_defs_decode_back_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	270	u8_defs_decode_back	char	static,const,unsized,file
src/enc/enc_utf8.c	308	u8_decls_back_step_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	328	u8_defs_back_step_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	331	u8_defs_back_step	char	static,const,unsized,file
src/enc/enc_utf8.c	378	u8_decls_fwd_step_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	392	u8_defs_fwd_step_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	395	u8_defs_fwd_step	char	static,const,unsized,file
src/enc/enc_utf8.c	431	u8_decls_var_valid_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	440	u8_decls_var_valid	char	static,const,unsized,file
src/enc/enc_utf8.c	443	u8_defs_var_valid_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	447	u8_defs_var_valid	char	static,const,unsized,file
src/enc/enc_utf8.c	476	u8_decls_valid_upto_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	492	u8_decls_valid_upto	char	static,const,unsized,file
src/enc/enc_utf8.c	495	u8_defs_valid_upto	char	static,const,unsized,file
src/enc/enc_utf8.c	543	sites_utf8	PcrecEncSite	static,const,unsized,file
src/enc/enc_utf8.c	548	entries_utf8	PcrecEncEntry	static,const,unsized,file
src/enc/enc_utf8.c	615	advance_utf8_doc	char	static,const,unsized,file
src/enc/enc_utf8.c	621	advance_utf8	char	static,const,unsized,file
src/enc/enc_utf8.c	643	start_cls_utf8	char	static,const,sized,file
src/enc/enc_utf8.c	678	start_guard_utf8	char	static,const,unsized,file
src/facts/facts.c	44	pf_deny	uint64_t	static,const,sized,file
src/facts/facts.c	49	pf_epoch	char	static,const,sized,file
src/facts/facts.c	53	pf_name	char	static,const,sized,file
src/facts/facts.c	62	walk_arm_name	char	static,const,sized,file
src/facts/facts.c	66	walk_arm_facts	uint32_t	static,const,sized,file
src/facts/facts.c	802	pf_kind_name	char	static,const,sized,file
src/facts/req.c	535	rn_choice_rows	struct{anon}	anon,file
src/facts/req.c	902	rr_alt_rows	struct{anon}	anon,file
src/facts/req.c	1303	rb_rep_rows	struct{anon}	anon,file
src/facts/req.c	1393	rb_zero_rows	struct{anon}	anon,file
src/facts/req.c	1823	rb_top_rows	RbTopRow	static,const,unsized,file
src/gen/attr_text.c	51	attr_texts	struct{anon}	anon,file
src/gen/callsite_rows.c	46	callsite_rows	CallSiteRow	static,const,unsized,file
src/gen/clskit.c	66	LEAF	LeafModel	static,const,sized,file
src/gen/clskit.c	142	TABLE_COST	struct{anon}	anon,file
src/gen/clskit.c	581	ROWS	ClsRow	static,const,sized,file
src/gen/clskit.c	773	TAB_ROWS	ClsTabRow	static,const,unsized,file
src/gen/clskit.c	853	DENY_FLAG	uint64_t	static,const,sized,file
src/gen/clskit.c	941	FORM_NAMES	char	static,const,sized,file
src/gen/emit_code.c	40	span_helpers	char	static,const,unsized,file
src/gen/emit_code.c	165	code_keep	CodeKeep	static,const,unsized,file
src/gen/emit_comb.c	56	fwd_sigs	FwdSig	static,const,unsized,file
src/gen/emit_comb.c	638	comb_names	char	static,const,unsized,file
src/gen/emit_dfa.c	1485	site_kinds	SiteKindRow	static,const,unsized,file
src/gen/emit_dfa.c	3077	ins	PcrecEntry	nonstatic,const,unsized,fnlocal
src/gen/emit_dfa.c	4237	acc_value_kinds	AccValueKind	static,const,unsized,file
src/gen/emit_dfa.c	6729	dfa_reprs	DfaRepr	static,const,unsized,file
src/gen/emit_dfa.c	6848	dfa_views	DfaView	static,const,unsized,file
src/gen/emit_dfa.c	7167	machines	Dfa	nonstatic,const,unsized,fnlocal
src/gen/emit_dfa.c	7237	dfa_seeds	DfaSeed	static,const,unsized,file
src/gen/emit_dfa.c	7477	dfa_accs	DfaAcc	static,const,unsized,file
src/gen/emit_dfa.c	7588	find_table_tag	char	static,const,sized,file
src/gen/emit_dfa.c	8176	next_keys	struct{anon}	anon,file
src/gen/emit_dfa.c	11300	cand_nodes	CandNode	static,const,sized,file
src/gen/emit_dfa.c	11578	cand_rows	CandRow	static,const,unsized,file
src/gen/emit_dfa.c	12558	pick_kind_name	char	static,const,unsized,file
src/gen/emit_dfa.c	12986	h	vm	nonstatic,const,unsized,fnlocal
src/gen/emit_dfa.c	13698	cand_absent	char	static,const,sized,file
src/gen/emit_dfa.c	14060	dfa_edges	DfaEdge	static,const,unsized,file
src/gen/emit_dfa.c	15543	revend_forms	RevendFormRow	static,const,unsized,file
src/gen/emit_dfa.c	15662	d	han	nonstatic,const,sized,fnlocal
src/gen/emit_iter.c	48	iter_retry_rows	PcrecIterRetryRow	static,const,unsized,file
src/gen/emit_subst.c	47	subst_types	char	static,const,unsized,file
src/gen/emit_subst.c	128	subst_check_setup	char	static,const,unsized,file
src/gen/emit_subst.c	201	support_names	char	static,const,unsized,file
src/gen/emit_subst.c	207	support_decls	char	static,const,unsized,file
src/gen/emit_subst.c	250	support_defs	char	static,const,unsized,file
src/gen/emit_subst.c	421	support_case	char	static,const,unsized,file
src/gen/emit_subst.c	813	case_rules	struct{anon}	anon,file
src/gen/emit_vm.c	333	t	vm_rung_bi	static,mut,sized,file
src/gen/emit_vm.c	334	vm_rung_kindname	char	static,const,sized,file
src/gen/emit_vm.c	352	t	vm_strat_bi	static,mut,sized,file
src/gen/emit_vm.c	353	vm_strat_kindname	char	static,const,sized,file
src/gen/emit_vm.c	380	t	vm_prune_bi	static,mut,sized,file
src/gen/emit_vm.c	381	vm_prune_kindname	char	static,const,sized,file
src/gen/emit_vm.c	1090	which	char	static,const,sized,fnlocal
src/gen/emit_vm.c	4175	empty	uint8_t	static,const,sized,fnlocal
src/gen/emit_vm.c	8853	vm_ctx_forms	VmCtxForm	static,const,unsized,file
src/gen/emit_vm.c	9788	cells	char	nonstatic,const,sized,fnlocal
src/gen/emit_vm.c	9804	cells	char	nonstatic,const,sized,fnlocal
src/gen/emit_vm.c	9829	vm_revdet_slot_desc	char	static,const,sized,2d,file
src/gen/emit_vm.c	9867	cells	char	nonstatic,const,sized,fnlocal
src/gen/emit_vm.c	9917	cols	char	static,const,sized,fnlocal
src/gen/emit_vm.c	10120	cols	char	static,const,sized,fnlocal
src/gen/emit_vm.c	10201	cols	char	static,const,sized,fnlocal
src/gen/emit_vm.c	10233	cols	char	static,const,sized,fnlocal
src/gen/emit_vm.c	10339	cols	char	static,const,sized,fnlocal
src/gen/emit_vm.c	10365	cols	char	static,const,sized,fnlocal
src/gen/emit_vm.c	10385	cols	char	static,const,sized,fnlocal
src/gen/emit_vm.c	10391	row	char	nonstatic,const,sized,fnlocal
src/gen/emit_vm.c	10403	cells	char	nonstatic,const,sized,fnlocal
src/gen/emit_vm.c	11432	vm_reseed_cal	VmReseedCal	static,const,sized,file
src/gen/entries.c	135	pr_dfa_search	PartRef	static,const,unsized,file
src/gen/entries.c	143	pr_dfa_find	PartRef	static,const,unsized,file
src/gen/entries.c	147	pr_dfa_own	PartRef	static,const,unsized,file
src/gen/entries.c	148	pr_to_search	PartRef	static,const,unsized,file
src/gen/entries.c	149	pr_to_match	PartRef	static,const,unsized,file
src/gen/entries.c	150	pr_to_caps	PartRef	static,const,unsized,file
src/gen/entries.c	153	pr_comp_search	PartRef	static,const,unsized,file
src/gen/entries.c	160	pr_comp_find	PartRef	static,const,unsized,file
src/gen/entries.c	167	pr_comp_match	PartRef	static,const,unsized,file
src/gen/entries.c	175	pr_vm_search	PartRef	static,const,unsized,file
src/gen/entries.c	176	pr_vm_search_fwd	PartRef	static,const,unsized,file
src/gen/entries.c	177	pr_vm_search_in	PartRef	static,const,unsized,file
src/gen/entries.c	181	pr_vm_match	PartRef	static,const,unsized,file
src/gen/entries.c	182	pr_vm_match_fwd	PartRef	static,const,unsized,file
src/gen/entries.c	183	pr_vm_match_in	PartRef	static,const,unsized,file
src/gen/entries.c	187	pr_vm_caps	PartRef	static,const,unsized,file
src/gen/entries.c	188	pr_vm_caps_fwd	PartRef	static,const,unsized,file
src/gen/entries.c	189	pr_vm_caps_in	PartRef	static,const,unsized,file
src/gen/entries.c	197	pr_vm_search_run	PartRef	static,const,unsized,file
src/gen/entries.c	203	pr_vm_find	PartRef	static,const,unsized,file
src/gen/entries.c	207	pr_vm_run	PartRef	static,const,unsized,file
src/gen/entries.c	216	pr_next_dfa	PartRef	static,const,unsized,file
src/gen/entries.c	223	pr_next_vm	PartRef	static,const,unsized,file
src/gen/entries.c	232	pr_next_n_dfa	PartRef	static,const,unsized,file
src/gen/entries.c	240	pr_next_n_vm	PartRef	static,const,unsized,file
src/gen/entries.c	250	pr_var_valid	PartRef	static,const,unsized,file
src/gen/entries.c	255	entry_rows	EntryRow	static,const,unsized,file
src/gen/entries.c	332	entry_names	char	static,const,sized,file
src/gen/known.c	495	cover_conj	CoverConj	static,const,unsized,file
src/gen/known.c	687	kn_all_ones	uint8_t	static,const,sized,file
src/gen/lmwalk.c	215	lm_next_declines	char	static,const,unsized,file
src/gen/lmwalk.c	275	lm_next_read	CompRead	static,const,unsized,file
src/gen/lmwalk.c	279	lmwalk_conj	LmConj	static,const,unsized,file
src/gen/memfn_sites.c	26	pcrec_deleg_sites	DelegRow	nonstatic,const,sized,file
src/gen/memfn_sites.c	272	akind_state_map	uint8_t	static,const,unsized,file
src/gen/memfn_sites.c	313	akind_state_name	char	static,const,unsized,file
src/gen/memfn_sites.c	314	akind_source_name	char	static,const,unsized,file
src/gen/memfn_sites.c	316	akind_unmeasured_name	char	static,const,unsized,file
src/gen/memfn_sites.c	791	routed_kind_name	char	static,const,unsized,file
src/gen/memfn_sites.c	841	stmt_entry_name	char	static,const,unsized,file
src/gen/memfn_stamps.c	48	ks_marks	char	static,const,unsized,file
src/gen/memfn_stamps.c	73	libc_names	char	static,const,unsized,file
src/gen/memfn_targets.c	27	simd_rows	SimdRow	static,const,unsized,file
src/gen/part_layout.c	54	class_tok	char	static,const,sized,file
src/gen/part_layout.c	58	value_tok	char	static,const,unsized,file
src/gen/part_layout.c	63	rank_tok	char	static,const,unsized,file
src/gen/part_layout.c	73	why_tok	char	static,const,sized,file
src/gen/part_layout.c	77	edge_rank_tok	char	static,const,sized,file
src/gen/part_layout.c	92	owned	PcrecEntry	static,const,unsized,file
src/gen/part_layout.c	204	art_rows	ArtRow	static,const,unsized,file
src/gen/part_layout.c	313	part_rows	PartRow	static,const,unsized,file
src/gen/part_layout.c	357	wrap_rows	WrapRow	static,const,unsized,file
src/gen/part_layout.c	482	head_rows	struct{anon}	anon,file
src/gen/stamp_kinds.c	44	stamp_rows	StampRow	static,const,unsized,file
src/gen/vm_stmt.c	694	vm_kind_rows	VmKindRow	static,const,sized,file
src/ir/dfa.c	189	ctx_rows	CtxContrib	static,const,unsized,file
src/ir/dfa.c	387	decline_kinds	DeclineKind	static,const,sized,file
src/ir/dfa.c	1086	v	int	nonstatic,const,sized,fnlocal
src/ir/dfa.c	1118	empty	int	nonstatic,const,sized,fnlocal
src/ir/dfa.c	1342	chk_resolve	ChkResolve	static,const,sized,2d,file
src/ir/dfa.c	1740	prime_machine	Dfa	static,const,sized,file
src/ir/dfa.c	1803	prime_walk_rows	struct{anon}	anon,file
src/ir/dfa.c	2417	acc_admit	AccAdmitRow	static,const,sized,file
src/ir/dfa.c	3451	build_kinds	BuildKind	static,const,unsized,file
src/ir/dfa.c	3615	from	int	nonstatic,const,sized,fnlocal
src/ir/dfa.c	4475	decline_rows	struct{anon}	anon,file
src/opt/callout.c	195	co_culprit_rows	CoCulpritRow	static,const,unsized,file
src/opt/lower_enc.c	435	lower_ops	LowerOps	static,const,unsized,file
src/opt/select_engine.c	256	engine_answer_rows	EngineAnswerRow	static,const,unsized,file
src/opt/select_engine.c	411	ISLAND_WHY	char	static,const,unsized,file
src/opt/select_engine.c	412	ISLAND_ANCHOR_WHY	char	static,const,unsized,file
src/opt/select_engine.c	429	ISLAND_PRODUCT_WHY	char	static,const,unsized,file
src/opt/select_engine.c	451	island_excls	IslandExcl	static,const,unsized,file
src/opt/select_engine.c	544	analyses	EngineAnalysis	static,const,unsized,file
src/opt/select_engine.c	847	pf_admits	PfAdmit	static,const,unsized,file
src/opt/select_engine.c	1388	esel_ends	FbList	static,const,unsized,file
src/parse/ctxnode.c	175	pcrec_look_rows	PcrecLookRow	nonstatic,const,unsized,file
src/parse/enabled.c	73	g_enabled_label	char	static,mut,sized,file
src/parse/enabled.c	74	g_enabled_modules	char	static,mut,sized,file
src/parse/enabled.c	117	STD1_MODULES	char	static,const,unsized,file
src/parse/enabled.c	125	g_named_sets	NamedFeatureSet	static,const,unsized,file
src/parse/enabled.c	153	kinds	RegKind	static,const,unsized,file
src/parse/ks_analysis.c	76	prov_fields	struct{anon}	anon,file
src/parse/ks_analysis.c	225	cells	char	nonstatic,const,sized,fnlocal
src/parse/ks_analysis.c	246	ihdr	char	static,const,unsized,fnlocal
src/parse/ks_analysis.c	317	cells	char	nonstatic,const,sized,fnlocal
src/parse/ks_analysis.c	326	analysis_derived	char	static,const,unsized,file
src/parse/mod_callouts.c	40	co_attr_names	char	static,const,sized,file
src/parse/mod_callouts.c	208	co_abi_names	char	static,const,unsized,file
src/parse/mod_code.c	42	code_langs	PcrecCodeLang	static,const,unsized,file
src/parse/mod_code.c	64	all	char	static,const,unsized,fnlocal
src/parse/mod_lookaround.c	114	la_rows	LaRow	static,const,unsized,file
src/parse/mod_lookaround.c	827	lb_rows	struct{anon}	anon,file
src/parse/mod_ucp.c	83	t_nd	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	84	t_xsp	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	85	t_xps	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	86	t_xwd	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	87	t_l	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	88	t_xan	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	89	t_ll	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	90	t_lu	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	91	t_cc	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	93	t_blank	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	98	t_vspace	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	100	t_xdigit	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	104	t_punct	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	107	t_graph_not	PcrecSetTerm	static,const,unsized,file
src/parse/mod_ucp.c	110	t_print_not	PcrecSetTerm	static,const,unsized,file
src/parse/mod_verbs.c	138	verb_upper	VerbName	static,const,unsized,file
src/parse/mod_verbs.c	207	verb_lower	VerbName	static,const,unsized,file
src/parse/mod_verbs.c	233	verb_tables	VerbTable	static,const,sized,file
src/parse/parse.c	132	nl_convs	NlConv	static,const,unsized,file
src/parse/parse.c	768	fold_rows	FoldRow	static,const,unsized,file
src/parse/registry.c	435	d_def	RegDef	static,const,unsized,file
src/parse/registry.c	436	D_def	RegDef	static,const,unsized,file
src/parse/registry.c	437	s_def	RegDef	static,const,unsized,file
src/parse/registry.c	438	S_def	RegDef	static,const,unsized,file
src/parse/registry.c	439	w_def	RegDef	static,const,unsized,file
src/parse/registry.c	440	W_def	RegDef	static,const,unsized,file
src/parse/registry.c	441	h_def	RegDef	static,const,unsized,file
src/parse/registry.c	442	H_def	RegDef	static,const,unsized,file
src/parse/registry.c	443	v_def	RegDef	static,const,unsized,file
src/parse/registry.c	444	V_def	RegDef	static,const,unsized,file
src/parse/registry.c	445	bare_N_def	RegDef	static,const,unsized,file
src/parse/registry.c	452	R_def	RegDef	static,const,unsized,file
src/parse/registry.c	468	wordb_def	RegDef	static,const,unsized,file
src/parse/registry.c	473	nwordb_def	RegDef	static,const,unsized,file
src/parse/registry.c	484	a_def	RegDef	static,const,unsized,file
src/parse/registry.c	485	e_def	RegDef	static,const,unsized,file
src/parse/registry.c	486	f_def	RegDef	static,const,unsized,file
src/parse/registry.c	487	n_def	RegDef	static,const,unsized,file
src/parse/registry.c	488	r_def	RegDef	static,const,unsized,file
src/parse/registry.c	489	t_def	RegDef	static,const,unsized,file
src/parse/registry.c	500	cx_def	RegDef	static,const,unsized,file
src/parse/registry.c	504	bare_x_def	RegDef	static,const,unsized,file
src/parse/registry.c	508	o_def	RegDef	static,const,unsized,file
src/parse/registry.c	512	octal0_def	RegDef	static,const,unsized,file
src/parse/registry.c	516	unicode_def	RegDef	static,const,unsized,file
src/parse/registry.c	529	z_def	RegDef	static,const,unsized,file
src/parse/registry.c	534	esc_rows	RegRow	static,const,unsized,file
src/parse/registry.c	895	group_rows	RegRow	static,const,unsized,file
src/parse/registry.c	1287	verb_rows	RegRow	static,const,unsized,file
src/parse/registry.c	1408	posix_def	RegDef	static,const,unsized,file
src/parse/registry.c	1439	classbracket_rows	RegRow	static,const,unsized,file
src/parse/registry.c	1543	possessive_def	RegDef	static,const,unsized,file
src/parse/registry.c	1553	quantsuffix_rows	RegRow	static,const,unsized,file
src/parse/registry.c	1605	bol_def	RegDef	static,const,unsized,file
src/parse/registry.c	1634	eol_def	RegDef	static,const,unsized,file
src/parse/registry.c	1642	cap_def	RegDef	static,const,unsized,file
src/parse/registry.c	1648	bare_rows	RegRow	static,const,unsized,file
src/parse/registry.c	1728	posix_names	PosixName	static,const,unsized,file
src/parse/rxt_schema.c	33	g_rows	RxtSchemaRow	static,const,unsized,file
src/parse/rxt_source.c	565	rxt_find_row_keys	struct{anon}	anon,file
src/parse/rxt_source.c	2074	k	char	static,const,unsized,fnlocal
src/parse/rxt_source.c	2124	pfx	char	static,const,unsized,fnlocal
src/parse/rxt_source.c	5040	rxt_columns	char	static,const,unsized,file
src/parse/scans.c	195	delims	char	static,const,unsized,fnlocal
cli/main.c	1079		struct{inline}	inline,file
cli/main.c	1263		struct{inline}	inline,file
memfn/src/compose.c	1756		struct{inline}	inline,file
memfn/src/finder.c	790		struct{inline}	inline,file
memfn/src/targets.c	213		struct{inline}	inline,file
memfn/src/window.c	3146		struct{inline}	inline,file
src/core/compile.c	1839		struct{inline}	inline,fnlocal
src/core/compile.c	1964		struct{inline}	inline,file
src/core/ks_measures.c	27		struct{inline}	inline,file
src/core/ks_measures.c	32		struct{inline}	inline,file
src/dump/findings_dump.c	245		struct{inline}	inline,fnlocal
src/gen/emit_code.c	274		struct{inline}	inline,file
src/gen/emit_subst.c	494		struct{inline}	inline,fnlocal
src/gen/entries.c	345		struct{inline}	inline,file
src/gen/known.c	640		struct{inline}	inline,fnlocal
src/gen/memfn_sites.c	41		struct{inline}	inline,file
src/gen/part_layout.c	87		struct{inline}	inline,file
src/opt/lower_enc.c	290		struct{inline}	inline,fnlocal
src/parse/mod_code.c	137		struct{inline}	inline,file
src/parse/mod_uprops.c	198		struct{inline}	inline,fnlocal
src/parse/subst_template.c	353		struct{inline}	inline,fnlocal
```

## Existing homes per general-form concept (my census, BEFORE reading the note)
- admission/applies: engine_answer_rows, analyses, island_excls (select_engine.c); pf_admits (select_engine.c:847); pflw_rows, st_whys (compile.c); prime_walk_rows, build_kinds, acc_admit, ctx_rows (ir/dfa.c); acc_value_kinds (emit_dfa.c); compound_rows (A1..A5), compound_place, a1_reads (compound.c); MODE_ADMITS (cli/main.c); iter_retry_rows (emit_iter.c); kindrow.def
- stamp/name: stamp_rows (stamp_kinds.c); entry_rows/entry_names/entry_enc (entries.c); ENGINE_NAMES (cli); part_engine (compound.c); comb_names; vm_*_kindname (emit_vm.c); decline_kinds names
- deny lever: axes.def; harness_levers.def; walk_arms.def; facts.def deny column + pf_deny; kit_levers (memfn compose.c); deny_map (memfn_sites.c:41); DENY_FLAG (clskit.c); has_lever (limits.c)
- order: fit_rungs + fit_seq_legal (compile.c); SIZE_TERM_LADDER; engine_answer_rows row order; esel_ends; vm_rung_kindname / vm_strat
- hand-off: DELEG_SITE (12 rows) + MF_H_* (7); vocab[] (memfn compose.c:1756); entry_rows + pr_* entry tables; split_parts (compound.c); frame_receives (frame.c)
- fallback: fit_rungs (decline/fit ladder); decline_kinds + decline_rows (ir/dfa.c); iter_retry_rows; lm_next_declines; frame_receives DECLINE frames; esel_ends
- budget: limits.def; raise_only.def; limit_reads/limit_name (limits.c); TUNE_TABLE (tune.c); SIZE_TERM_LADDER/abort_over; plan_cost.def (kit)
- restriction: island_excls; compound_place / SPLIT_GUARDS; part_layout.def; chk_resolve (checker obligation)
- presence: memfn presence.c run_modes; DELEG_SITE PRE (MF_OP_ALL_PRESENT); facts.def presence facts
- scoped restore: unwind_rows[PCREC_UNWIND_N] + frame_receives (frame.c)
- observable/trace: fit_trace_label_names (compile.c); st_whys; ISLAND_WHY*; decline_kinds; esel_ends (--list-axes cells); find_queries/find_kind_rows (findings.c); facts.def (--emit-facts); AXIS_DESC (axes_dump.c); co_culprit_rows
