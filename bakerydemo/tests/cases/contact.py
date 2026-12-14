"""CONTACT — 문의."""

REQUIRED = "This field is required."


class ContactCases:
    # F-CONTACT-001 · T-CONTACT-001-FUNC-001 — 문의 폼의 칸
    def test_contact_001_form_fields(self):
        form = " | ".join(self.out["contact_form"]["text"])
        for label in ["Subject", "Your Name", "Your Email", "Purpose", "Comment", "Question", "Feedback", "Body"]:
            with self.subTest(label):
                self.assertIn(label, form, f"문의 폼 {label}")
        self.same_as_original("contact_form")

    # F-CONTACT-002 · T-CONTACT-002-FUNC-001 — 잘못된 입력은 저장되지 않고 같은 폼이 다시 나온다
    def test_contact_002_invalid_input(self):
        rows = [  # (이름, 스냅샷 키, 기대 새 제출 수)
            ("누락: 빈 폼", "contact_invalid", None), ("누락: 일부만 채움", "contact_partial", 0), ("비정상: 이메일 형식", "contact_bad_email", 0),
        ]
        for name, key, new_submissions in rows:
            with self.subTest(name):
                snapshot = self.out[key]
                if new_submissions is not None:
                    self.assertEqual((snapshot["status"], snapshot["new_submissions"]), (200, new_submissions), f"{name}(응답 코드, 저장된 문의 수)")
                self.same_as_original(key)
        # ⚠ 원본은 빈 폼일 때만 「This field is required.」를 보인다(일부만 채우거나 이메일이 틀려도 오류 문구가 없다)
        self.assertIn(REQUIRED, self.out["contact_invalid"]["text"], "빈 폼의 오류 문구")
        self.assertEqual(self.out["contact_partial"]["errors"], [], "일부만 채운 폼에는 오류 문구가 없다(원본 특성)")

    # F-CONTACT-003 · T-CONTACT-003-FUNC-001 — 올바른 입력은 감사 화면과 제출 1건
    def test_contact_003_valid_submission(self):
        self.assertEqual(self.out["contact_valid_new_submissions"], 1, "보낸 문의가 저장된 수(건)")
        self.assertEqual(self.out["contact_valid"]["text"], ["Contact Us", "Thanks!", "We've received your message and will get back to you shortly."], "감사 화면")
        self.same_as_original("contact_valid")
        self.same_as_original("contact_valid_new_submissions")

    # F-CONTACT-004 · T-CONTACT-004-FUNC-001 — 올바른 입력은 알림 메일 1통
    def test_contact_004_mail(self):
        self.assertEqual(self.out["contact_mail"]["count"], 1, "만들어진 메일 수(통)")
        self.same_as_original("contact_mail")
