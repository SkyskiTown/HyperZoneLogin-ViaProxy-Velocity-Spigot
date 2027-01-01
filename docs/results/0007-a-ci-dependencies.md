# Run 0007-A: public CI and runtime dependency acquisition

Source: cd64b8fe350258b156002d4e483112f999a1501c

[GitHub Actions run 53090434522](https://github.com/SkyskiTown/HyperZoneLogin-ViaProxy-Velocity-Spigot/actions/runs/53090434522), standard ubuntu-24.04, job 164400468488 reported success. Exact commit checkout verified in job. Core forwarding 38/38; challenge 35/35; Velocity 4.4.1 and 4.4.2 API checks 15/15 each. 103 cases total. Both original Velocity builds have identical SHA256 cadbe24e75402667878076926486a55651b71809d739b31dafd6b3c99e13f67f; core SHA256 972246a8fcbe81b011bc2980401be6d83bd8b480a16cb6e8d2c717ddcca27555.

Downloaded the complete CI original-output archive (only own JARs and case-level result summaries). Archive SHA256 independently verified against the Actions artifact digest: 8ebc28dcc7dc435129661832bb646c856f4d0bec5b9b42a3c0f7398e56de585a. Permanent repository copy: artifacts/ci/0007/public-regression-0007.zip. No upstream binaries or raw game logs. Runtime dependency preparation below was executed from remotely verified source in a private temporary directory. No real authentication or world entry is claimed by these tests.

```text
PASS DEP com.github.ben-manes.caffeine:caffeine:2.9.3 SHA256=1e0a7bbef1dd791653143f3f05d0e489934bf5481e58a87c9e619cd46b68729b
PASS DEP com.github.waffle:waffle-jna:3.3.0 SHA256=301cb389402618a0a8e7fb56c4b47e20f1f9c774f99a3d7272435bae2d323580
PASS DEP com.google.errorprone:error_prone_annotations:2.10.0 SHA256=a249d4d25dfb86d41e6c82fc335df580189f0c9feeabdc53233fc1e5060724a1
PASS DEP com.google.protobuf:protobuf-java:3.25.1 SHA256=48a8e58a1a8f82eff141a7a388d38dfe77d7a48d5e57c9066ee37f19147e20df
PASS DEP com.h2database:h2:2.1.214 SHA256=d623cdc0f61d218cf549a8d09f1c391ff91096116b22e2475475fce4fbe72bd0
PASS DEP com.mysql:mysql-connector-j:8.4.0 SHA256=d77962877d010777cff997015da90ee689f0f4bb76848340e1488f2b83332af5
PASS DEP com.warrenstrange:googleauth:1.5.0 SHA256=cdd0e9782ac5037aa9162b06a89a728f60ad6d99c7872fdde3bda24216ae1a13
PASS DEP com.zaxxer:HikariCP:5.0.1 SHA256=26d492397e6775b4296737a8919bf04047afe5827fdd2c08b4557595436b3a2b
PASS DEP commons-codec:commons-codec:1.14 SHA256=a128e4f93fabe5381ded64cf2873019e06030b718eb43ceeae0b0e5d17ad33e9
PASS DEP commons-logging:commons-logging:1.2 SHA256=daddea1ea0be0f56978ab3006b8ac92834afeefbd9b7e4e6316fca57df0fa636
PASS DEP io.leangen.geantyref:geantyref:1.3.16 SHA256=7f1d591092d5142b6aaa7cf59f94c4c74d57dbeef03b2f8262949f8f36bac6e3
PASS DEP jakarta.activation:jakarta.activation-api:2.1.3 SHA256=01b176d718a169263e78290691fc479977186bcc6b333487325084d6586f4627
PASS DEP jakarta.mail:jakarta.mail-api:2.1.3 SHA256=8051b58d75f982f9a5b963b3765426e824b2a64865ef0af17205e455b98db05c
PASS DEP me.lucko:jar-relocator:1.7 SHA256=6f7d1184e17a90788797e3b9b2e34b87ff9e02bd623851052d78709071c3bb82
PASS DEP net.java.dev.jna:jna-platform:5.13.0 SHA256=474d7b88f6e97009b6ec1d98c3024dd95c23187c65dabfbc35331bcac3d173dd
PASS DEP net.java.dev.jna:jna:5.13.0 SHA256=66d4f819a062a51a1d5627bffc23fac55d1677f0e0a1feba144aabdd670a64bb
PASS DEP net.kyori:adventure-api:4.19.0 SHA256=59820e9c7cf54b9f678ad63f543b5af64525b593c2971bb6ba3c3b0b59ddf6ff
PASS DEP net.kyori:adventure-key:4.19.0 SHA256=1ac641c1ba1b441c496526328e92768c84d2d7725edd9c4514529f2ff13b0cf7
PASS DEP net.kyori:adventure-text-minimessage:4.19.0 SHA256=52bf331e5cf3e3f1623d17979779834b6509feed02f471367c594f2b8d049003
PASS DEP net.kyori:examination-api:1.3.0 SHA256=c9237ffecb05428f6eff86216246ac70ce0b47b04c08ea7ca35020fde57f8492
PASS DEP net.kyori:examination-string:1.3.0 SHA256=7d01fc25a4bb3af0e1662685455f4541fbf4626216ea5846e455c1491e156b8c
PASS DEP net.kyori:option:1.1.0 SHA256=97b69b4b17dfe02217c9131ad342564cbc9aebd04c75eb689639b5f78fd4b11c
PASS DEP org.apache.httpcomponents:httpclient:4.5.12 SHA256=bc5f065aba5dd815ee559dd24d9bcb797fb102ff9cfa036f5091ebc529bd3b93
PASS DEP org.apache.httpcomponents:httpcore:4.4.13 SHA256=e06e89d40943245fcfa39ec537cdbfce3762aecde8f9c597780d2b00c2b43424
PASS DEP org.bstats:bstats-base:3.2.1 SHA256=ea9af6291004e1e7b1ae820105c48803f513ffdd0229edfd5f2402ea7e8ff9a0
PASS DEP org.bstats:bstats-velocity:3.2.1 SHA256=6454a6cb5885a7ca98384744aced7551c8734d63e20b3779bd24a397d37f7459
PASS DEP org.checkerframework:checker-qual:3.32.0 SHA256=b66e025da0a6bf85f0b7f5fdadca832a32771f85a12cac1401a3c0cd8fd73ccd
PASS DEP org.eclipse.angus:angus-activation:2.0.2 SHA256=6dd3bcffc22bce83b07376a0e2e094e4964a3195d4118fb43e380ef35436cc1e
PASS DEP org.eclipse.angus:angus-mail:2.0.4 SHA256=87301865584bad9170662b3eeef0350aaafea4522483e38e54ae87dc3df3e958
PASS DEP org.jetbrains.exposed:exposed-core:0.58.0 SHA256=d20fd4bfc41d34a0a81871219a121d1d44a75e8f8467254c50e40aa6b750719d
PASS DEP org.jetbrains.exposed:exposed-jdbc:0.58.0 SHA256=b24d2f7825b397cc177554d99ba32f49e80d08c4072ab1d1bb7730a86468757d
PASS DEP org.jetbrains.kotlin:kotlin-reflect:2.0.0 SHA256=111bd906921937f76da17760641116d04b57a7a12fcf980efe7c6767f45179f0
PASS DEP org.jetbrains.kotlin:kotlin-stdlib-jdk7:1.8.0 SHA256=4c889d1d9803f5f2eb6c1592a6b7e62369ac7660c9eee15aba16fec059163666
PASS DEP org.jetbrains.kotlin:kotlin-stdlib-jdk8:1.8.0 SHA256=05b62804441b0c9a1920b6b7d5cf7329a4e24b6258478e32b1f046ca01900946
PASS DEP org.jetbrains.kotlin:kotlin-stdlib:2.1.0 SHA256=d6f91b7b0f306cca299fec74fb7c34e4874d6f5ec5b925a0b4de21901e119c3f
PASS DEP org.jetbrains.kotlinx:kotlinx-coroutines-core-jvm:1.10.1 SHA256=069c5988633230e074ec0d39321ec3cdaa4547c49e90ba936c63d8fc91c8c00d
PASS DEP org.jetbrains:annotations:23.0.0 SHA256=7b0f19724082cbfcbc66e5abea2b9bc92cf08a1ea11e191933ed43801eb3cd05
PASS DEP org.mariadb.jdbc:mariadb-java-client:3.4.1 SHA256=f60e4b282f1f4bdb74f0a26436ba7078a5e480b6f6702f6a7b45d9ba5e604a24
PASS DEP org.ow2.asm:asm-commons:9.7 SHA256=389bc247958e049fc9a0408d398c92c6d370c18035120395d4cba1d9d9304b7a
PASS DEP org.ow2.asm:asm-tree:9.7 SHA256=62f4b3bc436045c1acb5c3ba2d8ec556ec3369093d7f5d06c747eb04b56d52b1
PASS DEP org.ow2.asm:asm:9.7 SHA256=adf46d5e34940bdf148ecdd26a9ee8eea94496a72034ff7141066b3eea5c4e9d
PASS DEP org.slf4j:jcl-over-slf4j:2.0.7 SHA256=41806757e1d26dae5d6db2ca7d4a5176eed2d6e709cd86564d4a11dab0601742
PASS DEP org.slf4j:slf4j-api:2.0.9 SHA256=0818930dc8d7debb403204611691da58e49d42c50b6ffcfdce02dadb7c3c2b6c
PASS DEP org.spongepowered:configurate-core:4.2.0 SHA256=06c1e9f7789a189af0c0156ebe9f469da7cc674233f43e8133c83131edd9f7e0
PASS DEP org.spongepowered:configurate-extra-kotlin:4.2.0 SHA256=2e66c5b722b4a4fdd702ee9d11e61f1e93bf61abe3ba87f20640dcacc0d4dfc9
PASS DEP org.spongepowered:configurate-hocon:4.2.0 SHA256=ff13759a465998107f8898150751b9d0cf77b5b5ffb9b5ec16ccea9cf229893e
PASS DEP org.xerial:sqlite-jdbc:3.47.1.0 SHA256=4164d95347aeab42b754cabb7945b93e54f29ddb2eded967dbe979b4045cb685
HZL_DEPENDENCIES passed=47 failed=0
```
