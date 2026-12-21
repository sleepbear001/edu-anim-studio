"""无密钥时用于 API 联调的快速排序微课。"""


def quicksort():
    lessons = [
        ("选一个数，拆成两个小问题", "把八、三、五、一、七排成升序。如果先选出五，能不能一次确定它最终的位置？",
         ["8    3    5    1    7", "从基准值开始理解分治"]),
        ("分区 · 让 5 归位", "以五为基准。三和一比五小，移到左边。八和七比五大，移到右边。五已经归位，但两边还没有排好。",
         ["3   1   |   5   |   8   7", "分区只保证两侧与基准的大小关系"]),
        ("递归 · 分别整理两侧", "现在只看左右两组。左边交换三和一，右边交换八和七。每个子问题只剩一个数时就不用再分了。",
         ["1   3   |   5   |   7   8", "长度不超过 1 时停止"]),
        ("每次都能平分吗？", "如果总是选到最小值，每轮只能减少一个元素。随机选基准可以降低连续出现这种情况的概率。",
         ["均衡分区通常更快", "随机选基准仍有最坏情况", "想一想，有重复值时怎样做三路分区？"])]
    facts = [
        ("分区", "基准值", "本例中，基准 5 左侧有两个更小的数，因此它排在第三位。"),
        ("递归", "终止条件", "空区间和单元素区间天然有序。"),
        ("复杂度", "划分平衡性", "随机选择基准时，对互异元素期望耗时 O(n log n)，最坏为 O(n²)。")]
    questions = [
        ("第一轮分区后，5 在第几位？", ["A. 第二位", "B. 第三位"], "B"),
        ("只有一个元素的区间还需要分区吗？", ["A. 不需要", "B. 需要"], "A"),
        ("随机选基准能排除最坏情况吗？", ["A. 能", "B. 不能"], "B")]
    return dict(
        knowledge_analysis=dict(summary="快速排序用基准划分序列，再递归处理子区间。",
                                learning_objectives=["手算一轮分区", "解释递归终止条件", "判断最坏情况"],
                                prerequisites=["数组", "递归"], key_difficulties=["分区后两侧未必有序"]),
        symbol_ledger=[dict(symbol_id="pivot", name="基准值", latex="p", meaning="本轮用于比较的元素",
                            color_hex="#F59E0B")],
        scenes=[dict(title=t, narration=n, visual_description="展示" + "，".join(b),
                     scene_type=["title_card", "manim_animation", "manim_animation", "summary_card"][i],
                     symbols_used=["pivot"], visual=dict(template_props=dict(bullet_points=b)))
                for i, (t, n, b) in enumerate(lessons)],
        resources=dict(
            knowledge_cards=[dict(card_id=f"card_{i}", tag=a, title=b, content=c)
                             for i, (a, b, c) in enumerate(facts)],
            quizzes=[dict(quiz_id=f"quiz_{i}", question=q, question_type="single_choice", options=o,
                          answer=a, explanation=facts[i][2], difficulty=["基础", "进阶", "挑战"][i])
                     for i, (q, o, a) in enumerate(questions)],
            courseware_markdown="# 快速排序\n\n" + "\n\n".join(f"## {t}\n{n}" for t, n, _ in lessons)))
