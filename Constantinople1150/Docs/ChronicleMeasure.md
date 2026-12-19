# The long measure · O alcance do bastão

At the market stalls, Leon turns his left sleeve towards you. He lends you a wooden staff. Try to touch the cloth once. Now do it with his staff in the way.

On Windows choose `Develop.cmd Staff` for an unsaved rehearsal or `Develop.cmd RPG` to meet Leon in a campaign. With the server running, try [the lesson at night](http://127.0.0.1:11500/?practice=staff&hour=night) or [a set at half speed](http://127.0.0.1:11500/?practice=staff&match=1&tempo=.5). In a campaign, finish any active delivery, then speak with Leon and choose **Borrow a staff and learn to parry**.

1. Step in once with **W**. At 1.54 m, tap **Z**. A quick touch catches the sleeve. From 1.94 m you will hear only air.
2. Leon covers the cloth. Press **C** to move his staff with both hands.
3. Wait for his hands to rise. Press **X** to catch the blow. At the knock, tap **Z** to return. The game remembers that tap through the rebound. Holding **X** before he lifts will stop the blow but leaves you no opening.
4. Try another answer. Step back with **S** before he lifts. Once his staff has fallen, step back in with **W** and touch the sleeve with **Z**.
5. Press **E** to play to three touches. Both sides can score. Return the staff between sets or through **Esc** at any time. The four buttons below Leon also work by touch.

Look through the traveller's eyes with **V**, change hour with **L** and adjust the light with **F3**. The game restores the traveller's position and view on return. Reloading during the exercise takes you back to the market. The loan leaves the pack, purse and quests alone. The campaign remembers the completed lesson, number of wins and fewest touches conceded in a win.

## No mercado

Leão vira a manga esquerda para você e lhe empresta um bastão. Tente tocar o tecido. Depois tente de novo com o bastão dele no caminho.

Para treinar sem gravar, escolha `Develop.cmd Staff` ou abra o [treino à noite](http://127.0.0.1:11500/?practice=staff&hour=night&lang=pt). Na campanha, termine a entrega em andamento e escolha **Pegar um bastão e treinar a defesa** na conversa com Leão.

1. Avance com **W** e dê um toque com **Z** quando chegar a 1,54 m. A 1,94 m o bastão só corta o ar.
2. Quando ele cobrir a manga, pressione **C** para afastar o bastão dele com as duas mãos.
3. Espere as mãos dele subirem. Aperte **X** para aparar. Ao ouvir a batida, dê um toque com **Z**. Se mantiver a guarda desde o início, você se protege, mas perde a chance de responder.
4. Experimente recuar com **S** antes do golpe. Assim que ele baixar o braço, avance com **W** e responda com **Z**.
5. Use **E** para disputar uma série. Vence quem tocar a manga do outro três vezes. Para devolver o bastão, abra a pausa com **Esc** ou use o botão no fim da série. Em uma tela de toque, use os quatro botões abaixo de Leão.

Use **V** para mudar de câmera, **L** para mudar a hora e **F3** para ajustar a luz. Se você recarregar a página durante o treino, voltará à feira com seus itens e tarefas. A campanha guarda o treino concluído, o número de vitórias e o menor número de toques sofridos em uma vitória.

## Contact study · Estudo do contato

In the rehearsal, **F4** opens [a second pair of actors](http://127.0.0.1:11500/?practice=staff&desk=1) while the game waits. Choose **Adjust** to swap the attacker, weight, target or hour. Compare a guard held from the start with the last possible catch. The desk stages either extreme even if you pressed partway through. With the slider released, move by 10 ms with the arrow buttons. **Space** plays, **V** switches perspective and **F4** returns to the exchange.

Select **Export** to save the cut, world contact, camera choices, stereo position, cast hashes and paired animation stamps as JSON. Choose **Sound** to open [Ash and linen](ChronicleStaffSound.md). Use **Load F4** on one side to hear that strike, copy it to the other side and change the target. Both tools run locally.

No treino avulso, **F4** abre o [estudo do contato](http://127.0.0.1:11500/?practice=staff&desk=1&lang=pt) sem alterar a partida. Em **Ajustar**, escolha quem ataca, o golpe, o alvo e a hora. Compare a guarda antecipada e o último instante para aparar. As setas avançam ou recuam 10 ms. **Espaço** reproduz, **V** troca a câmera e **F4** volta ao treino. Escolha **Exportar**, abra **Som** e use **Abrir F4** para ouvir a cena.

## Working on the pair

* The [rule clock](../Chronicle/Engine/measure.mjs) samples at 100 Hz. A step covers 40 cm in 440 ms. The guard takes 120 ms to rise. The touch branches at 200 ms and lands at 320 ms. The press branches at 460 ms and lands at 600 ms. The last valid guard selects the blocked path before the two motions separate. A late guard cannot pull the wood sideways.
* Both world rigs and the eye rig use the same branch and tick. The first-person arms share depth with Leon during the lesson, so his staff can pass in front of the hands. Keep the baked eye offset and the lens together. A visually centred overlay can hide a real miss.
* The target ring marks the authored point at impact. It stays hidden for a miss. Review the entire strike on both sides of the mark. A clean crossing in one still can conceal an earlier intersection.
* [The stand](../Chronicle/Engine/practice-light.mjs) reuses the district's standing candelabrum. Its wick stays at the same position during an orbit. If the paving is uneven or obstructed, skip the stand. In daylight or steady rain draw only the wax and metal. As a shower sets in, a cooler wash replaces the warm light.
* To regenerate after a change to the grips, poses or camera, start in `Constantinople1150/Chronicle` with the project Python environment and a prepared district. Keep separate cast trials outside the source tree.

```powershell
python -X utf8 Characters/build.py --courier --only player leon
python -X utf8 Characters/check.py --all-frames
node --test Tests/measure.test.mjs Tests/staff-sound.test.mjs
python -X utf8 Tools/staff_journey.py --tempo 1 --hour night --output ../../Work/Chronicle/Staff/Night
python -X utf8 Tools/staff_journey.py --lang pt --click --width 390 --height 844 --output ../../Work/Chronicle/Staff/Phone
python -X utf8 Tools/staff_journey.py --campaign --output ../../Work/Chronicle/Staff/Loan
```

**Evidence D · Escolha artística.** Leon, this lesson on the Mese around 1150, the targets, distances, scoring and loan are original game fiction. The movement is authored for these rigs. The drill makes no claim to reconstruct a documented Byzantine fencing school. Leão e as regras do treino são invenções para o jogo.
