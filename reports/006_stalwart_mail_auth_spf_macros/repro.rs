use mail_auth::{
    dns::TxtRecordParser,
    spf::{Mechanism, SpfRecord, Variables},
};

fn main() {
    let mut vars = Variables::new();
    vars.set_domain(b"a.b.c.example.org".as_slice());

    let invalid_cases = [
        ("zero_d0", "v=spf1 exists:%{d0}.example.com -all"),
        ("zero_d00", "v=spf1 exists:%{d00}.example.com -all"),
        ("unclosed_eof", "v=spf1 exists:%{d"),
        ("reversed_dr2", "v=spf1 exists:%{dr2}.example.com -all"),
        ("delim_before_digit", "v=spf1 exists:%{d.2}.example.com -all"),
        ("split_digits_d2_r3", "v=spf1 exists:%{d2.r3}.example.com -all"),
        ("double_r_drr", "v=spf1 exists:%{drr}.example.com -all"),
    ];

    let mut wrongly_accepted = 0usize;
    for (name, rec) in invalid_cases {
        match SpfRecord::parse(rec.as_bytes()) {
            Ok(spf) => {
                wrongly_accepted += 1;
                let expanded = match &spf.directives[0].mechanism {
                    Mechanism::Exists { macro_string } => {
                        macro_string.eval(&vars, "", true).into_owned()
                    }
                    _ => String::new(),
                };
                println!("BUG | {name:<18} | ACCEPTED -> {expanded}");
            }
            Err(err) => {
                println!("OK  | {name:<18} | REJECTED ({err:?})");
            }
        }
    }

    assert!(
        SpfRecord::parse(b"v=spf1 exists:%{d2r}.example.com -all").is_ok(),
        "valid RFC 7208 §7.1 control %{d2r} must parse"
    );
    println!("wrongly_accepted={wrongly_accepted}/{}", invalid_cases.len());
}
