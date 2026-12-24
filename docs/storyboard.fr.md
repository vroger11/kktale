# Storyboard — Les Contes de Krikri (kktales) — Version française

Version française complète du storyboard. Les identifiants de scènes, personnages, drapeaux
(flags), choix, conditions et transitions sont identiques à `docs/storyboard.md` (version
anglaise) ; seule la partie textuelle est traduite ici.

## Titre et interface

- **Titre :** Les Contes de Krikri
- **Sous-titre :** Une aventure burlesque d'épées, de bière et de trolls très mal élevés
- **Langues principales :** français (`fr`) et anglais (`en`)
- **Apparence de Benoit :** chevalier large et bien bâti, barbe pleine, bien formée et homogène, sans moustache.
- **Loris et David :** ils n'ont aucun lien de parenté. Le cousin mentionné par chacun dans sa scène est un personnage distinct et sans rapport avec l'autre ; ne jamais suggérer de lien entre l'elfe et le musicien.
- **Cour royale :** il n'y a pas de reine ; le roi Roro est célibataire. Si Krikri accepte son invitation dans `ending_yes`, elle devient plus tard la nouvelle reine du royaume. Ne jamais mentionner de reine avant cette fin.
- **Dialogue conditionnel :** les répliques marquées « Si <drapeau> » ou « Si <drapeau> n'est pas défini » (par exemple `companions_joined` ou `drunk`) ne se jouent que sur la branche correspondante.

### Libellés d'interface à localiser

| Clé anglaise | Texte français |
| --- | --- |
| `New Game` | `Nouvelle partie` |
| `Continue` | `Continuer` |
| `Quit` | `Quitter` |
| `A VISUAL NOVEL` | `UN ROMAN VISUEL` |
| `Enter: new game   |   Esc: quit` | `Entrée : nouvelle partie   |   Échap : quitter` |
| `Save` | `Sauver` |
| `Title` | `Titre` |
| `Game saved to slot {slot}.` | `Partie sauvegardée dans l'emplacement {slot}.` |
| `No saved game found.` | `Aucune sauvegarde trouvée.` |
| `Loaded slot {slot}.` | `Emplacement {slot} chargé.` |
| `Save failed: {error}` | `Échec de la sauvegarde : {error}` |
| `Load failed: {error}` | `Échec du chargement : {error}` |
| `Could not load save: {error}` | `Impossible de charger la sauvegarde : {error}` |
| `Could not load story: {error}` | `Impossible de charger l'histoire : {error}` |
| `Could not open a game window: {error}` | `Impossible d'ouvrir la fenêtre de jeu : {error}` |
| `Narration` | `Narration` |
| `Space / Click  >>` | `Espace / Clic  >>` |
| `What will you do?` | `Que faites-vous ?` |
| `Play Again` | `Rejouer` |
| `Title Screen` | `Écran titre` |
| `THE END` | `FIN` |
| `Thank you for playing.` | `Merci d'avoir joué.` |
| `Enter: play again   |   Esc: title   |   Q: quit` | `Entrée : rejouer   |   Échap : titre   |   Q : quitter` |

## Écrans

### 1. `village_arrival` (scène de départ)

1. narration : Le ferry cogne le quai du Trépord avec la grâce d'une vache qui s'assoit. Une chevalière rousse solitaire descend, son armure maculée de sel et les yeux tournés vers la forêt.
2. `krikri` : Le Trépord. Drôle de nom. Drôle de petit village. Toujours aucune trace de Nicolas.
3. narration : Elle porte une lettre d'une voisine : Nicolas a été enlevé par des monstres, et la lettre la supplie d'avertir le roi à Dame Carcasse du danger que représentent les ravisseurs.
4. narration : Elle n'a aucune idée d'où Nicolas est retenu. Quelque part dans le village, une taverne fait du bruit.
5. `krikri` : Commençons par cet endroit.

### 2. `tavern`

1. narration : À l'intérieur de la taverne, le sol est collant et le feu bruyant. Un grand chevalier en belle armure raconte une histoire à un serviteur maigrichon qui porte un plateau.
2. `benoit` : — et donc j'ai dit au dragon : « Pas un mardi ! » Et il s'est excusé.
3. `guigui` : Il n'a pas dit ça. Il s'est caché derrière moi. J'ai les marques de brûlure pour le prouver.
4. `benoit` : Ignore Guigui, étrangère. Je suis messire Benoit, chevalier du roi, et voici mon mal de tête loyal.
5. `krikri` : Je m'appelle Krikri. Je cherche un ami. Cheveux bruns, sourire gentil, probablement enlevé par des monstres.
6. `guigui` : Enlevé, dites-vous ? Ça ressemble à un travail de chevalier. Pas lui — un vrai.
7. narration : Guigui ricane et pousse une chope vers le bord de la table. Benoit se penche en arrière, curieux de voir ce que fera l'étrangère.

- **Choix :**
  1. « S'asseoir et partager une tournée. » → `bar_drink`, `set_flags: ["shared_round", "companions_joined"]`
  2. « Gifler Benoit. » → `bar_slap_benoit`, `set_flags: ["slapped_benoit", "companions_joined"]`
  3. « Faire tomber Guigui de son tabouret. » → `bar_fight_guigui`
  4. « Les ignorer et sortir seule. » → `bar_leave_alone` (sans `companions_joined` ; Benoit et Guigui la suivent en secret de loin)

### 3. `bar_drink`

1. narration : Krikri tire une chaise. Benoit verse quatre doigts de bière dans une chope de la taille d'un casque, et Guigui fait semblant de ne pas remarquer le verre supplémentaire qu'il se sert.
2. `benoit` : Aux amis pas encore sauvés !
3. `krikri` : Et aux maux de tête qui viennent avec la bonne compagnie.
4. `guigui` : Je l'aime bien. Benoit, elle est déjà plus intelligente que toi.
5. narration : Quand les chopes sont vides, Benoit a juré d'avertir le roi, Guigui a volé une miche pour la route, et tous les deux suivent Krikri dehors.

### 4. `bar_fight_guigui`

1. narration : Krikri glisse sa botte derrière le tabouret de Guigui et le fait basculer en arrière. Il atterrit dans un tonneau de navets avec un couinement.
2. `guigui` : Agression ! Trahison ! Violation de navets !
3. `benoit` : Ha ! Bien frappé ! Mais personne ne renverse mon serviteur à part moi. Tu veux essayer un vrai chevalier, l'étrangère ?
4. narration : Benoit se lève et balance les bras comme un homme qui s'échauffe pour une danse très bruyante. Guigui sort du tonneau en grimaçant un sourire.

- **Choix :**
  1. « Accepter aussi le défi de Benoit. » → `bar_fight_both`, `set_flags: ["companions_joined"]`
  2. « Proposer un toast et appeler ça égal. » → `bar_truce`, `set_flags: ["bar_truce", "companions_joined"]`

### 5. `bar_fight_both`

1. narration : Benoit charge avec un rugissement qui fait trembler les chopes. Krikri fait un pas de côté, lui tape le genou avec le pommeau, et le laisse glisser sur un banc. Guigui essaie de la faire trébucher et finit encore par terre.
2. `benoit` : Ha ! Tu te bats comme une vraie chevalière — pas de ruses déloyales, seulement des ruses malignes. On vient avec toi !
3. `guigui` : Quelqu'un doit porter les provisions. Et prévenir le roi. Et porter les provisions.
4. `krikri` : Alors suivez-moi. On part pour la forêt avant que la bière ne fasse plus d'effet.

### 6. `bar_truce`

1. narration : Krikri lève sa chope au lieu de son épée. Benoit cligne des yeux, puis rit assez fort pour faire trembler sa barbe.
2. `benoit` : Un toast ! Je n'ai pas perdu un combat avec autant de grâce depuis des années. Guigui, prends nos capes. On escorte l'étrangère jusqu'au roi.
3. `guigui` : D'accord. Mais je facture les navets à la couronne.

### 7. `bar_leave_alone`

1. narration : Krikri part sans un mot. La porte de la taverne se referme derrière elle.
2. `guigui` : Elle n'a pas pris notre bière. Ni nos conseils. Je la respecte presque.
3. `benoit` : Une étrangère qui part seule vers la forêt ? Absurde. Guigui, prends le fromage. On la suit.
4. narration : Des bottes claquent derrière Krikri dans le chemin boueux, puis s'arrêtent net dès qu'elle se retourne. Benoit et Guigui la suivent en se cachant de buisson en buisson, convaincus d'être extrêmement discrets.

### 8. `bar_slap_benoit`

1. narration : La paume de Krikri claque contre la joue de Benoit avec un bruit qui fait vaciller le feu de cheminée. Toute la taverne se tait.
2. `benoit` : Elle... elle vient de me gifler ? Guigui, tu as vu ça ?
3. narration : Le plateau de Guigui claque sur le sol. Il se plante entre Krikri et Benoit, les yeux brillants, sa cuillère à servir levée comme une rapière.
4. `guigui` : Comment oses-tu gifler mon Benoit ! Cette joue est sous ma protection — et sous mon affection secrète, ardente et extrêmement digne ! En garde !
5. narration : Il se fend avec la cuillère. Krikri pare avec un pied de chaise.

- **Choix :**
  1. « Gagner le duel sans le blesser. » → `bar_slap_resolution`
  2. « Lui laisser un point pour l'amour. » → `bar_slap_resolution`

### 9. `bar_slap_resolution`

1. narration : Après un bref duel cliquetant, Guigui touche l'épaulette de Krikri du bout de sa cuillère et se fige, horrifié par sa propre victoire. Benoit ramasse la cuillère tombée, profondément ému.
2. `benoit` : Guigui, tu as défendu mon honneur avec une cuillère à servir. J'ai toujours su que tu avais ça en toi.
3. `guigui` : Quelqu'un doit bien le faire ! Toi, tu ne le feras certainement pas, espèce de bellâtre au crâne épais.
4. narration : Guigui devient écarlate et Benoit lui tape sur l'épaule, parfaitement inconscient. Personne dans la taverne n'a le cœur de lui expliquer.
5. `krikri` : Si vous avez fini tous les deux, je dois encore prévenir le roi. Vous venez ?
6. narration : Guigui glisse la cuillère à sa ceinture comme un trophée. Benoit rit, attrape sa cape, et tous les deux suivent Krikri vers la forêt.

### 10. `village_music`

1. narration : Sur la place du village, un homme maigre en veste verte rapiécée joue d'un pipeau en bois tandis que deux pigeons et une poule très perplexe écoutent. On entend Benoit et Guigui se disputer sur la direction à prendre.
2. `david` : Ah, une voyageuse ! Je suis David, diseur de vérités, joueur de pipeau et propriétaire du plus beau chapeau chantant du Trépord.
3. `krikri` : Votre chapeau ne chante pas.
4. `david` : Il est timide. Laissez-lui le temps.
5. narration : Son air est assez joyeux pour raccourcir la route. La porte de la forêt se dresse derrière le puits.

- **Choix :**
  1. « Rester écouter l'air de David. » → `david_riddle_1`
  2. « Sauter la musique et entrer directement dans la forêt. » → `forest_fork`

### 11. `david_riddle_1`

1. `david` : La forêt grouille de sentiers à langue fourchue et de trolls à langue fourchue. Réponds à mes énigmes ! Première : qu'est-ce qui a quatre pattes le matin, deux à midi, et vole mon déjeuner le soir ?
2. narration : Il tapote son pipeau contre sa paume et fait un clin d'œil au ciel. La poule s'approche, attendant une réponse.

- **Choix (le joueur répond à l'énigme) :**
  1. « Un troll avec une canne. » → `david_mock_1`
  2. « Ton cousin. » → `david_riddle_2`
  3. « Un musicien très honnête. » → `david_mock_1`

### 12. `david_mock_1`

1. narration : David se plie en deux de rire. La poule glousse ce qui ressemble fort à un acquiescement.
2. `david` : Faux ! Magnifique ! J'ai posé une énigme, pas demandé l'avis d'un mouton égaré. Même mon chapeau chantant est gêné, et il est timide !
3. `krikri` : C'est une énigme piège, pas vrai ?
4. `david` : Toute bonne énigme est à moitié piège et à moitié déjeuner. Réessaie — ou prends le chemin bruyant et laisse les trolls noter tes réponses.

- **Choix :**
  1. « Réessayer la première énigme. » → `david_riddle_1`
  2. « Abandonner et suivre le chant le plus fort. » → `troll_glade`

### 13. `david_riddle_2`

1. `david` : Bravo ! Mon cousin sera furieux que tu le connaisses. Maintenant la deuxième énigme : ça n'a ni torche, ni pieds, ni bonnes manières, et pourtant ça éclaire le bon chemin. Qu'est-ce que c'est ?
2. narration : Il fait un clin d'œil au ciel. Quelque part au-dessus des nuages, la lune fait de son mieux.

- **Choix (le joueur répond à l'énigme) :**
  1. « La lune — elle ne ment jamais. » → `moonlit_path`, `set_flags: ["answered_david"]`
  2. « La lanterne d'un troll — plus c'est fort, mieux c'est. » → `david_mock_2`
  3. « Ton chapeau chantant. » → `david_mock_2`

### 14. `david_mock_2`

1. narration : David rit aux éclats et manque de lâcher son pipeau. La poule gonfle ses plumes de gêne par procuration.
2. `david` : Faux ! Je t'ai demandé ce qui éclaire le bon chemin, pas ce qui vole mon déjeuner ou chante dans mon chapeau ! Lève les yeux, chevalière — le ciel te fait des signes depuis tout à l'heure.
3. `krikri` : Le ciel n'a ni pieds ni bonnes manières...
4. `david` : Exactement ! Réessaie, ou prends le chemin bruyant et laisse les trolls te corriger.

- **Choix :**
  1. « Réessayer la deuxième énigme. » → `david_riddle_2`
  2. « Abandonner et suivre le chant le plus fort. » → `troll_glade`

### 15. `forest_fork`

1. narration : Les arbres se referment sur le chemin comme un rideau. Un sentier luit d'une douce lumière de lanterne ; l'autre résonne de rires nasillards et du claquement de massues en bois.
2. `krikri` : Une lumière discrète ou une dispute bruyante. Nicolas dirait que le bruyant est certainement un piège.
3. narration : Quelque part dans les branches, un oiseau nocturne se moque d'elle.

- **Choix :**
  1. « Suivre la chaude lumière des lanternes. » → `louloute_glade_1`
  2. « Suivre les rires et les grognements. » → `troll_glade`

### 16. `moonlit_path`

1. narration : Le clair de lune se rassemble sur le sentier comme de l'argent renversé. Les arbres s'éclaircissent en une clairière ronde où une petite silhouette est assise derrière une table pliante, en train de mélanger des gobelets.
2. `krikri` : Une table au milieu d'une forêt. C'est soit un piège, soit un pique-nique très ambitieux.

### 17. `loris_meet`

1. `loris` : Une cliente ! Bienvenue, grande chevalière ! Je suis Loris, humble elfe, honnête joueur, et propriétaire de la deuxième plus belle table de la forêt.
2. `krikri` : Que s'est-il passé avec la plus belle table ?
3. `loris` : Mon cousin l'a gagnée. Une histoire tragique. Joue avec moi et regagne-la ? Une pièce pour entrer — ou une bonne histoire — et je paie en potions, bibelots et sagesse de valeur douteuse !

- **Choix :**
  1. « Jouer à son jeu de gobelets. » → `loris_cups`
  2. « Demander ce qu'il veut en échange. » → `loris_talk`
  3. « Refuser poliment et partir vers le château. » → `castle_gate`

### 18. `loris_talk`

1. `loris` : Ce que je veux ? Seulement la joie de voir quelqu'un perdre avec élégance ! Et peut-être une pièce. Et puis la satisfaction d'un vainqueur malin.
2. `krikri` : Ça fait trois choses.
3. `loris` : Je suis un elfe ambitieux. Le prix du jour est un Tonique de Lune-Claire — ça garde la tête claire comme une cloche, même dans un château plein de mauvaise bière.

- **Choix :**
  1. « Jouer au jeu de gobelets après tout. » → `loris_cups`
  2. « Le laisser à ses gobelets. » → `castle_gate`

### 19. `loris_cups`

1. narration : Loris pose trois gobelets en bois sur la table et cache un caillou blanc comme la lune sous celui du milieu. Ses mains se floutent dans un mélange enjoué.
2. `loris` : Regarde bien ! Gauche, droite, milieu, dodelinement, tour de magie ! Où est la lune ?
3. narration : Il tapote les gobelets, puis son cœur. Le gobelet du milieu est le plus proche de sa manche, qu'il essaie très fort de ne pas regarder.

- **Choix :**
  1. « Choisir le gobelet du milieu. » → `loris_win`, `set_flags: ["won_tonic", "has_tonic"]`
  2. « Choisir le gobelet de gauche. » → `loris_lose`
  3. « Choisir le gobelet de droite. » → `loris_lose`

### 20. `loris_win`

1. narration : Krikri soulève le gobelet du milieu. Le caillou blanc comme la lune brille dessous, et Loris pousse un soupir de désespoir théâtral.
2. `loris` : Volée ! Escroquée ! Bernée par une chevalière au visage impassible ! Prends ton prix, femme terrifiante.
3. narration : Il presse une petite fiole d'argent dans sa main. Le Tonique de Lune-Claire a un goût de menthe froide et de chance.
4. `krikri` : Et la table ?
5. `loris` : Ah, je la regagnerai à mon cousin la semaine prochaine. Le chemin de Dame Carcasse est droit devant — attention aux ombres.

### 21. `loris_lose`

1. narration : Krikri soulève le gobelet de gauche. Il contient un champignon. Celui de droite en contient aussi un, encore plus suffisant.
2. `loris` : Un classique ! La lune était sous mon cœur tout du long — et mon cœur était sous ma manche ! Pas de potion pour toi, l'amie, mais je vais te confier un secret : la bière du château est infecte.
3. `krikri` : Bon à savoir.
4. narration : Loris lui fait signe vers le chemin de Dame Carcasse, déjà en train d'arranger ses gobelets pour la prochaine voyageuse.

### 22. `louloute_glade_1`

1. narration : Le sentier des lanternes finit devant une chaumière tordue, incrustée dans un chêne ancien. Une sorcière est assise sur le perron, lisant des rayons de lune dans une tasse fumante.
2. `louloute` : Assieds-toi, enfant aux cheveux roux. La lune n'arrête pas de crier à ton sujet depuis ce soir. Très impolie, la lune.
3. `krikri` : Je cherche quelqu'un. Nicolas. Enlevé par des monstres.
4. `louloute` : La lune montre un château dont la couronne est mal posée. Quand tu rencontreras le roi, parle doucement. Il est sous une lourde ombre.
5. `louloute` : Et un vieil ami à moi a peut-être mal tourné. Si tu vois un inconnu aux cheveux roux dont le visage n'est que ténèbres, souviens-toi : la voix que tu connais n'est pas la main qui la tient.

- **Choix :**
  1. « Demander qui est ce vieil ami. » → `louloute_1_warning`, `set_flags: ["met_louloute"]`
  2. « La remercier et prendre la route de Dame Carcasse. » → `castle_gate`, `set_flags: ["met_louloute"]`

### 23. `louloute_1_warning`

1. `krikri` : Qui est ce vieil ami ?
2. `louloute` : Il s'appelle D. C'était l'enfant le plus malin du bois, et la lune l'aimait. Puis il a décidé qu'il préférait posséder la lumière plutôt que la partager.
3. `louloute` : Il cache maintenant son visage derrière l'ombre. Ne fais jamais confiance à un homme aux cheveux roux qui refuse de le montrer.
4. `krikri` : Cheveux roux et pas de visage. Je m'en souviendrai.

### 24. `troll_glade`

1. narration : Une bande de trolls bosselés dégringole de derrière les rochers. Ils sont courts, larges, et sentent la cave qui a appris à se disputer.
2. narration : Troll : « Hé, chevalière reluisante ! Ton casque on dirait une marmite qui a raté sa vie ! »
3. narration : Troll : « Et la barbe de ton ami on dirait qu'un écureuil a emménagé et fondé une famille ! »
4. `guigui` (conditionnel) :
   - Si `companions_joined` : `guigui` (`sneaky`) : C'est étrangement précis.
   - Si `companions_joined` n'est pas défini : narration : Derrière un rocher à la lisière de la clairière, la voix de Guigui couine : « C'est étrangement précis ! » Un buisson frémit, et Benoit chuchote : « Chut, elle va nous entendre ! »
5. narration : Les trolls gloussent et tapent leurs massues sur les rochers, bloquant le chemin de Dame Carcasse.

- **Choix :**
  1. « Mieux les vanner qu'eux. » → `troll_insult_win`, `set_flags: ["beat_trolls"]`
  2. « Dégainer et charger. » → `troll_fight`, `set_flags: ["fought_trolls"]`
  3. « S'éclipser vers la lumière des lanternes. » → `louloute_glade_1`

### 25. `troll_insult_win`

1. `krikri` : Au moins j'ai un casque. Vous trois, on dirait des quenelles qui ont perdu contre un pot de colle !
2. narration : Les trolls hoquettent. L'un se tient la poitrine. Un autre s'assoit lourdement, comme transpercé par une flèche très malpolie.
3. narration : Troll : « Elle... elle a retourné notre insulte contre nous ! Et elle était mieux ! Fuyons ! »
4. `benoit` (conditionnel) :
   - Si `companions_joined` : `benoit` (`friendly`) : Un duel d'esprit ! Guigui, note ça. On doit le raconter au roi.
   - Si `companions_joined` n'est pas défini : narration : Derrière le rocher, la voix de Benoit tonne : « Un duel d'esprit ! Guigui, note ça. On doit le raconter au roi ! » Un buisson le fait taire frénétiquement.
5. `guigui` (conditionnel) :
   - Si `companions_joined` : `guigui` (`sneaky`) : Je note « les trolls ont pleuré comme des oignons ».
   - Si `companions_joined` n'est pas défini : narration : Un peu plus loin, la voix de Guigui répond : « Je note "les trolls ont pleuré comme des oignons". » Le buisson éternue.

### 26. `troll_fight`

1. narration : Krikri charge, l'épée haute. Les trolls fouettent l'air avec leurs massues, ratant largement leur cible et se frappant entre eux trois fois.
2. narration : Elle envoie une massue dans un étang, un autre troll dans un buisson, et le troisième troll se révèle être deux trolls sous un même chapeau.
3. `guigui` (conditionnel) :
   - Si `companions_joined` : `guigui` (`sneaky`) : Voilà un titre ! « La chevalière vainc les trolls ; le chapeau se rend. »
   - Si `companions_joined` n'est pas défini : narration : Depuis la sécurité d'un buisson très éloigné, Guigui lance : « Voilà un titre ! "La chevalière vainc les trolls ; le chapeau se rend." » Le buisson se cache derrière un rocher.
4. `benoit` (conditionnel) :
   - Si `companions_joined` : `benoit` (`boastful`) : J'ai aidé en me tenant héroïquement à l'écart !
   - Si `companions_joined` n'est pas défini : narration : Quelque part dans les fougères, Benoit ajoute : « J'ai aidé en me tenant héroïquement à l'écart ! » Un casque disparaît précipitamment derrière une fougère.

### 27. `castle_gate`

1. narration : Sur la colline du nord se dresse Dame Carcasse, un château bâti de pierre noire et d'entêtement. Ses bannières claquent au vent comme du linge plein d'opinions.
2. **Si `companions_joined` n'est pas défini** — narration : Derrière Krikri, un buisson siffle bruyamment. Deux casques dépassent d'un rocher — Benoit et Guigui, qui essaient de faire croire qu'ils ne la suivaient pas depuis le début.
3. **Si `companions_joined` n'est pas défini** — `krikri` (`neutral`) : Vous pouvez sortir, maintenant. Je ne mords pas.
4. **Si `companions_joined` n'est pas défini** — `benoit` (`boastful`) : On ne se cachait pas ! On admirait... tactiquement les buissons.
5. **Si `companions_joined` n'est pas défini** — `guigui` (`sneaky`) : Elle a dit qu'elle ne mordait pas. C'est pratiquement une invitation royale.
6. `benoit` : Dame Carcasse ! J'ai déjà gardé cette porte tout un après-midi. Il ne s'est rien passé, et c'était glorieux.
7. `guigui` : Tu t'es endormi, et une oie a mangé ton déjeuner. Je raconte aussi cette partie au roi ?
8. narration : Un conseiller au très haut chapeau surgit sur les marches et passe devant eux. Des gardes dirigent discrètement Benoit et Guigui vers le corps de garde.
9. `emilien` : Une chevalière étrangère ! Sa Radieuse Majesté voudra vous rencontrer. Entrez — attention au pont-levis, il mord.

### 28. `emilien_welcome`

1. narration : La porte de Dame Carcasse s'ouvre en grinçant. Benoit et Guigui sont entraînés au corps de garde pour faire briller leurs armures — qu'ils le veuillent ou non.
2. `emilien` : Bienvenue, chevalière étrangère ! Je suis Emilien, conseiller de Sa Radieuse Majesté, le roi de ce royaume. Vous avez l'air d'avoir soif.
3. `krikri` : J'ai l'air d'une chevalière avec des nouvelles urgentes.
4. `emilien` : Les nouvelles urgentes se livrent mieux après un sympathique concours de boisson. Règle de la maison. Le roi adore les champions.
5. narration : Un serviteur pose deux énormes chopes, une cruche de bière et une petite fougère en pot.

- **Choix :**
  1. « Accepter le défi de boisson d'Emilien. » → `drinking_game_1`
  2. « Glisser le tonique de lune dans sa bière et boire sans risque. » → `drinking_game_tonic`, `set_flags: ["sober", "used_tonic"]`, `requires: ["has_tonic"]`
  3. « Refuser et dégainer son épée. » → `fight_emilien`

### 29. `drinking_game_1`

1. narration : Emilien avale la première chope d'un seul trait et la repose bruyamment. La mousse jaillit dans les airs.
2. `emilien` : À ton tour, dame chevalière. Cul sec — à moins que l'air marin n'ait affaibli ta poigne ?
3. narration : La deuxième chope arrive. La fougère en pot regarde avec ce qui ressemble à de l'espoir.

- **Choix :**
  1. « Descendre la chope et en redemander une. » → `drinking_game_2`
  2. « En verser la moitié dans la fougère en pot. » → `drinking_game_sober`, `set_flags: ["sober"]`

### 30. `drinking_game_2`

1. narration : La deuxième chope d'Emilien tangue comme un navire dans la tempête. Il plisse les yeux vers Krikri et rate sa propre bouche une fois.
2. `emilien` : Ha ! Tu... tu as la tête d'un... d'un truc à grosse tête. Deuxième tour !
3. narration : La troisième chope est posée entre eux. La salle commence à sembler agréablement chaude.

- **Choix :**
  1. « Finir la deuxième chope. » → `drinking_game_drunk`, `set_flags: ["drunk"]`
  2. « Poser la chope et proclamer sa victoire. » → `drinking_game_sober`, `set_flags: ["sober"]`

### 31. `drinking_game_sober`

1. narration : Emilien vide sa part et s'effondre sur le côté avec un soupir heureux. La tête de Krikri reste merveilleusement claire.
2. `emilien` : Injuste... complètement injuste... Je te déclare championne de la cour pour la bière !
3. narration : Il tire une corde de cloche, annonçant sa victoire à tout le château.

### 32. `drinking_game_drunk`

1. narration : La troisième chope descend toute seule — trop facilement. Krikri sourit au plafond, qui tangue décidément.
2. `emilien` : Un champion digne de ce nom ! Viens, viens, le roi doit rencontrer... hic... le plafond... je veux dire le roi !
3. narration : Emilien la présente avec une grande révérence tandis que la salle bascule doucement sous ses bottes.

### 33. `drinking_game_tonic`

1. narration : Pendant qu'Emilien se retourne pour chercher une autre chope, Krikri débouche le tonique de lune et le vide dans sa bière. La boisson devient légèrement argentée.
2. `emilien` : Un toast à Dame Carcasse ! Que ton foie soit aussi brave que ton épée !
3. narration : Emilien s'effondre joyeusement sur sa troisième chope. Krikri repose la sienne sans un seul hoquet, claire comme le clair de lune.

### 34. `fight_emilien`

1. narration : Krikri refuse le concours de boisson de façon traditionnelle : en dégainant son épée et en la pointant vers les chopes de bière.
2. `emilien` : Un duel ! Splendide ! J'ai déjà combattu un tonneau et gagné aux points.
3. narration : Emilien s'empare d'une rapière de cérémonie et renverse deux chaises. La fougère en pot se met à l'abri derrière un pilier.

- **Choix :**
  1. « Le désarmer avec un mouvement élégant. » → `fight_emilien_win`, `set_flags: ["fought_emilien", "sober"]`
  2. « Le plaquer dans le tonneau de bière. » → `fight_emilien_win`, `set_flags: ["fought_emilien", "sober"]`

### 35. `fight_emilien_win`

1. narration : Emilien s'étale près du tonneau de bière, brandissant sa rapière en signe de reddition et riant trop fort pour se relever.
2. `emilien` : Excellente forme ! Brutal, mais excellent ! On ne m'avait pas aussi bien battu depuis le tournoi royal.
3. narration : Il remet son col en place, offre son bras à Krikri et la conduit à la salle du trône pour rencontrer le roi.

### 36. `throne_drunk`

1. narration : Emilien présente une Krikri très vacillante au roi. Elle entend son nom pour la première fois — le roi Roro — tandis que la cour se tait et parie discrètement pour savoir si elle va faire une révérence ou s'effondrer.
2. `roro` : Une chevalière étrangère, qui sent ma meilleure bière. Qu'en penses-tu, Nicolas ? On la couronne ou on la roule à l'écurie ?
3. narration : La tête de Krikri se redresse d'un coup en entendant ce nom. Un jeune homme en robe sombre avance dans la lumière des torches près du trône — c'est Nicolas.
4. `krikri` : Nicolas ?! Qu'est-ce que tu fais ici ? Et pourquoi la salle est-elle en double ?
5. `nicolas` : C'est un danger pour votre règne, sire. Mettez-la en prison jusqu'au matin.
6. `krikri` : En prison ? M-mais je n'ai même pas eu de dessert...
7. narration : Les gardes la prennent par les deux bras. Elle ne se souvient pas que la cellule était aussi étourdissante.

### 37. `throne_sober`

1. narration : Emilien présente Krikri au roi. Elle entend son nom pour la première fois — le roi Roro — tandis qu'il se penche en avant, soudain très intéressé par la chevalière étrangère.
2. `roro` : Des cheveux roux, un regard assuré, et tu as battu mon conseiller au concours de boisson. Où Dame Carcasse cachait-elle donc une telle chevalière ?
3. narration : Roro tend la main vers sa chope — et sa main tremble. La salle se refroidit.
4. `roro` : Nicolas... j'ai... froid. Ma tête...
5. narration : Un jeune homme en robe sombre sort de derrière le trône. Le souffle de Krikri se coupe — c'est Nicolas.
6. `krikri` : Nicolas ?! Qu'est-ce qu'ils t'ont fait ?
7. `nicolas` : C'est elle qui rend le roi malade ! La chevalière étrangère l'a maudit — arrêtez-la et conduisez-la en prison sur-le-champ !
8. `krikri` : Attendez — qui vous a donné le droit de commander à un roi ?
9. narration : Les gardes la saisissent avant qu'elle n'atteigne le trône. Nicolas sourit d'un sourire qui n'atteint pas ses yeux.

### 38. `prison_cell`

1. narration : La cellule est froide, étroite, décorée début Moyen Âge. Quelque part dans le couloir, un garde ronfle avec un dévouement professionnel.
2. `krikri` : Pas de Nicolas. Pas de roi. Pas de plan. Merveilleux. La première chose à faire, c'est sortir.
3. **Si `drunk`** — narration : Une migraine lui martèle le crâne comme un tambour de troll. Elle se souvient de la troisième chope et regrette profondément la deuxième.
4. **Si `drunk`** — `krikri` (`tipsy`) : La prochaine fois que je sauve un royaume, je m'arrête à deux chopes. Voire une.
5. narration : Un anneau de fer desserré traîne près du tabouret du garde, juste hors de portée. Une pierre fendue bouge sous sa botte.

- **Choix :**
  1. « Attraper le trousseau de clés du garde avant qu'il ne tombe. » → `prison_qte_2`, `set_flags: ["qte_catch"]`
  2. « Arracher la pierre descellée du mur. » → `prison_qte_2`, `set_flags: ["qte_pry"]`

### 39. `prison_qte_2`

1. narration : Vite ! Le garde renâcle et se penche sur son tabouret. La porte de la cellule s'ouvre d'un doigt.
2. `krikri` : Pas de bruit, Krikri. Pense à Nicolas. Pense au dessert.
3. narration : La lueur des torches balaie le couloir. Deux gardes approchent — l'un porte un trousseau de clés très bruyant.

- **Choix :**
  1. « Rouler derrière la charrette de bière. » → `prison_corridor`
  2. « Se cacher dans l'armure vide. » → `prison_corridor`

### 40. `prison_corridor`

1. narration : Les gardes passent en trombe. Krikri, déjà sortie de sa cellule, se glisse dans le couloir — et manque de percuter une silhouette maigre familière qui surgit derrière une armure avec un trousseau de clés volées et un plateau de pain.
2. `guigui` : Krikri ?! Par la barbe de Benoit — j'allais justement venir te délivrer ! Comment tu es sortie ? Tu as crocheté la serrure ? J'avais tout un plan !
3. `krikri` : Une pierre descellée, des mains vives et un garde endormi. Tu disais ?
4. `guigui` : J'ai emprunté les clés du garde, du pain, et un plan — enfin, la moitié d'un plan. Peu importe ! Écoute : Nicolas est dans ce royaume depuis le mois dernier. Le roi agit bizarrement avec lui, et les trolls sont partout depuis son arrivée.
5. `guigui` : Sauve le royaume, et je le jure sur la barbe de Benoit, la couronne t'aidera à retrouver ton ami. S'il te plaît ? J'ai déjà choisi la ballade héroïque.

- **Choix :**
  1. « Je vais sauver le royaume. Que dois-je faire ? » → `quest_accept`, `set_flags: ["accepted_quest"]`
  2. « Non. Je ne suis venue que pour Nicolas. » → `quest_decline`, `set_flags: ["declined_quest"]`

### 41. `quest_accept`

1. narration : Guigui rajuste sa veste, désigne l'escalier des domestiques, puis montre du doigt une traînée de petites lanternes qui luisent au-delà du mur du château.
2. `guigui` : Suis ces lanternes à travers le bois et elles te mèneront directement à Louloute, la sorcière de la lune. Elle est la seule à pouvoir t'expliquer comment briser le sort du roi — elle explique les choses impossibles mieux que moi.
3. `krikri` : Alors je vais trouver Louloute. Et ensuite j'aurai une longue conversation très bruyante avec Nicolas.
4. `guigui` : Prends d'abord l'escalier des domestiques. Les gardes ne l'utilisent jamais parce que les marches se plaignent.

### 42. `quest_decline`

1. `krikri` : Je suis désolée. Je ne suis pas venue sauver un royaume. Je suis venue pour Nicolas — je peux encore le raisonner.
2. `guigui` : Le raisonner ? Il est sous une ombre et les trolls sont partout !
3. `krikri` : Les trolls sont un autre problème. Je ne veux pas m'en occuper. Il me faut juste un moyen d'approcher Nicolas.
4. `guigui` : Alors sors de ce château pendant que tu le peux encore. Retourne au Trépord et réfléchis — mais ne traîne pas trop.
5. `krikri` : Alors retour au Trépord.

### 43. `castle_escape`

1. narration : Krikri descend l'escalier gémissant des domestiques et sort par une porte de service de Dame Carcasse. Personne ne l'arrête ; un garde se contente de saluer ce qu'il prend pour un très grand panier à linge.
2. narration : Quand la lune est haute, elle est de retour au Trépord, arpentant les abords du puits et cherchant un plan pour approcher Nicolas sans que les trolls ou la garde royale s'en mêlent.
3. `krikri` : D'abord, trouver un moyen de parler à Nicolas. Ensuite, éviter tous les trolls de la forêt. Et puis —
4. narration : Un pipeau en bois joyeux se met à jouer non loin. L'air est fort, sautillant, et bien décidé à ruiner sa concentration.
5. `krikri` : Pas maintenant. Pas le chapeau chantant.

### 44. `back_to_david`

1. narration : David est assis sur le puits et joue de son pipeau en bois avec un enthousiasme débordant. Chaque note tombe sur le plan de Krikri comme une cuillère lâchée.
2. `krikri` : David, j'essaie de préparer un plan pour rejoindre Nicolas. Ta musique me perce le crâne.
3. `david` : Alors ma mission est accomplie ! Je composais justement une chanson sur toi : « La Forte Chevalière Rousse ».
4. `krikri` : Il me faut un moyen d'approcher Nicolas — et je ne veux pas m'occuper des trolls. Connais-tu quelqu'un qui puisse m'aider ?
5. `david` : Il y a bien une personne. Louloute, la sorcière de la lune dans le bois, connaît des sentiers qui n'apparaissent sur aucune carte. Je connais le sentier des lanternes qui mène à sa clairière.
6. narration : Il joue trois notes douces, et une traînée de lucioles s'élève du puits vers la forêt.
7. `david` : Suis les petites lumières. Et quand tu verras Louloute, dis-lui que David lui doit une tarte à la rhubarbe et des excuses.

### 45. `louloute_direct`

1. narration : Le sentier des lanternes ramène Krikri à la chaumière tordue. Louloute l'attend sur le perron avec sa tasse de rayons de lune, comme si elle n'avait pas bougé.
2. `louloute` : Guigui t'envoie et tu arrives les mains vides — bien. Une malédiction royale ne se brise pas avec ce que cache la poche d'un serviteur.
3. `krikri` : Il a dit que tu étais la seule à pouvoir m'expliquer comment briser le sort du roi.
4. `louloute` : Un Antidote de Lune. Il faut de l'eau de lune, un cercle de clair de lune et les mains chanceuses de Loris pour le remuer. Mon vieil ami D. murmure à travers Nicolas — coupe les fils de la marionnette et l'ombre montrera son visage.
5. `louloute` : Viens. Nous allons le préparer maintenant, puis tu réveilleras ton roi.

### 46. `louloute_via_david`

1. narration : Les lucioles dansent devant Krikri et s'arrêtent à la chaumière tordue dans le chêne. Louloute lève les yeux de sa lecture de lune et sourit comme si elle l'attendait depuis des années.
2. `louloute` : David t'envoie. Je sens sa mauvaise conscience d'ici. Il est gentil, même quand il raconte des histoires.
3. `krikri` : Je dois rejoindre Nicolas. Et le roi est sous un sort.
4. `louloute` : Alors nous allons préparer un Antidote de Lune — de l'eau de lune, du clair de lune et les mains chanceuses de Loris pour remuer. Mon vieil ami D. tire les ficelles de Nicolas ; libère le roi et nous pourrons peut-être libérer ton ami aussi.
5. `louloute` : Viens, chevalière rousse. L'elfe joueur se plaint déjà d'être en retard à un rituel auquel il n'a même pas encore été invité.

### 47. `potion_ritual`

1. narration : Louloute trace un cercle dans l'herbe et dispose un bol d'eau de lune, trois gobelets et une cuillère à l'air très sérieux. Des arbres trottine Loris, serrant sa table pliante contre lui comme un bouclier.
2. `loris` : Quelqu'un a demandé un rituel juridiquement distinct ? J'ai apporté mes gobelets porte-bonheur, ma deuxième plus belle table et un lot frais d'eau de lune — remuée, pas secouée !
3. `louloute` : Reste là, Loris, et ne joue pas avec la lune. Maintenant, chevalière rousse : une goutte d'eau de lune, une pincée de rosée de l'aube et une promesse de chevalier. Quand ça brillera d'argent, l'antidote sera prêt.
4. narration : Loris verse l'eau de lune dans le bol. Louloute remue une fois, deux fois, et le mélange devient argenté. Elle le verse dans une petite fiole et la presse dans la paume de Krikri.
5. `louloute` : Voilà. Un Antidote de Lune, brassé avec du clair de lune et un peu de triche. Verse-le sur le front du roi et dis : « Lève-toi, grand nigaud du soleil. »
6. `loris` : Je ne trichais pas ! J'améliorais... les chances de la lune. Reviens jouer aux cartes après avoir sauvé le royaume — je te fais la réduction des héros.
7. `krikri` : Marché conclu. D'abord, un roi à réveiller.

### 48. `free_roro`

1. narration : Krikri entre dans la salle du trône avec la fiole de Louloute cachée dans le poing. Le roi Roro est affalé sur son siège tandis que Nicolas se tient à côté de lui — et un cercle de gardes du palais se referme autour d'elle, épées tirées. Guigui et Benoit ne sont étrangement pas parmi eux.
2. `nicolas` : La chevalière étrangère est venue achever sa malédiction ! Gardes, saisissez-la !
3. narration : Guigui et Benoit s'avancent de derrière un pilier en essayant très fort de donner l'impression qu'ils n'ont jamais été du côté des gardes. Krikri a un battement de cœur pour choisir.

- **Choix (toutes mènent au même sauvetage) :**
  1. « Se battre jusqu'au trône. » → `free_roro_fight`, `set_flags: ["free_roro_fought"]`
  2. « Se rendre à Nicolas. » → `free_roro_yield`, `set_flags: ["free_roro_yielded"]`
  3. « Argumenter. » → `free_roro_argue`, `set_flags: ["free_roro_argued"]`

### 49. `free_roro_fight`

1. narration : Krikri esquive la première épée et fonce dans le cercle. Benoit plaque un garde contre une tapisserie avec des excuses héroïques, Guigui fait trébucher un autre avec un plateau à servir, et Emilien surgit derrière eux avec une bière pleine à la main, repoussant un garde de l'autre.
2. `emilien` : Règle de la maison ! On n'arrête pas un invité avant le toast — et on ne renverse pas ma bière ! J'ai su que Nicolas était maudit le jour où il a trouvé ma bière « trop pétillante » et demandé un verre d'eau !
3. `benoit` : Pour le roi ! Et pour ne pas retourner au corps de garde !
4. `guigui` : J'ai toujours rêvé de cogner un garde ! Dix sur dix, je recommencerai !
5. `nicolas` : Espèces d'idiots ! Arrêtez-la !
6. narration : Les gardes dégringolent comme des tonneaux, et Krikri atteint le trône, la fiole levée.

### 50. `free_roro_yield`

1. narration : Krikri lève lentement les mains. Nicolas rejette la tête en arrière et rit — un rire froid, emprunté, qui ne lui ressemble pas.
2. `nicolas` : La grande Krikri qui se rend ? Quelle déception. Gardes, prenez son épée !
3. narration : Comme un garde s'avance, Guigui s'évanouit bruyamment sur les clés, Benoit « rate » l'épée du garde en tentant de saluer, et Emilien, bière en main, laisse son plateau cliqueter sur le sol pour attirer l'attention des gardes. Dans la confusion, Krikri se glisse jusqu'au roi.
4. `guigui` : Oups. Mon évanouissement héroïque. Pour le roi !
5. `benoit` : Et c'était mon très noble trébuchement !
6. `emilien` : Et je ne suis qu'un conseiller assoiffé qui a fait tomber sa bière. Franchement, le vrai crime ici, c'est que Nicolas refuse de la boire — un homme qui refuse une bière gratuite mijote forcément quelque chose !

### 51. `free_roro_argue`

1. narration : Krikri hausse la voix au lieu de son épée.
2. `krikri` : Je suis venue sauver votre roi, pas le maudire ! Nicolas, tu es sous un sort — tu m'as menacée, tu as ordonné mon emprisonnement, et maintenant tu te caches derrière des gardes !
3. `guigui` : Elle a raison ! Nicolas est bizarre depuis le mois dernier — et il m'a fait cirer des armures pour vivre !
4. `benoit` : Et je suis chevalier du royaume ! Même moi je vois quand une marionnette crie des ordres !
5. `emilien` : Et je suis le conseiller du roi, bière en main ! Je vois Nicolas agir bizarrement depuis un mois — il grimace devant ma bière, ne boit que de l'eau et a même commandé une salade dans un château ! Gardes, écoutez la chevalière avant d'arrêter quelqu'un.
6. narration : Les gardes s'échangent des regards. Le sourire emprunté de Nicolas vacille. Pendant qu'ils hésitent, Krikri contourne la lame la plus proche et atteint le trône.
7. `nicolas` : Idiots ! Arrêtez-la !

### 52. `free_roro_awaken`

1. narration : Krikri débouche la fiole et en touche le front de Roro.
2. `krikri` : Lève-toi, grand nigaud du soleil.
3. narration : Le voile gris sur ses yeux se brise comme du givre au soleil.
4. `roro` : Par ma couronne — quel mal de tête de sorcière. Qui a mis des fils de marionnette sur mon trône ?
5. narration : Roro arrache sa longue épée de derrière le trône, où elle boudait depuis son couronnement, et la lève avec un grand sourire. Guigui et Benoit applaudissent depuis la porte, et Emilien lève sa bière bien haut sans en renverser une goutte.
6. `emilien` : Au roi ! À la chevalière ! À ma famille, à Marine, et à cette bière — qui a bravement survécu à un coup d'État et qui est tout aussi importante que les deux autres ! Nicolas n'a même jamais fini la sienne — j'aurais dû comprendre qu'il était malfaisant !
7. `nicolas` : Ce n'est pas fini, Krikri. L'ombre se souvient de toi.
8. narration : Nicolas file par une porte latérale vers la vieille grotte à la lisière du bois — l'endroit où les premiers trolls sont apparus.
9. `roro` : Tu as sauvé mon royaume et ma raison, chevalière étrangère. Mon épée est à toi jusqu'à ce que ton ami soit libre. Après lui !

### 53. `cave_entrance`

1. narration : La bouche de la grotte bâille sous des racines tordues. Des massues brisées et des pancartes d'insultes abandonnées jonchent l'entrée : « TA MÈRE T'HABILLE MAL » et « LAIT AIGRE POUR LES ROIS ».
2. `roro` : C'est ici que les premiers trolls ont rampé dehors. Tout l'endroit sent la mauvaise décision.
3. `krikri` : Nicolas est là-dedans. Je passe devant — si je ne reviens pas dans dix minutes, plains-toi fort.
4. `roro` : Dix minutes ? Je t'en donne cinq et j'entre avec l'épée et un discours très sévère.

### 54. `cave_fight_1`

1. narration : Dans la chambre la plus profonde, Nicolas attend avec une épée à la main et une ombre sur le visage qui ne lui appartient pas. Son sourire est faux.
2. `nicolas` : Krikri. Tu es venue jusqu'ici. D. disait que tu viendrais. Il dit que tu es arrivée trop tard.
3. `krikri` : Nicolas, écoute-moi. Tu détestes te battre. Tu as déjà perdu une dispute contre une miche de pain.
4. `nicolas` : C'était avant. Maintenant je sers le visage sombre.
5. narration : Il se fend. Le choc des lames résonne dans la grotte comme une cloche fêlée.

- **Choix :**
  1. « Parer son coup et le repousser. » → `cave_fight_1_parry`, `set_flags: ["cave_fight_parried"]`
  2. « Se baisser sous sa lame et faucher ses jambes. » → `cave_fight_1_sweep`, `set_flags: ["cave_fight_swept"]`

### 55. `cave_fight_1_parry`

1. narration : Krikri bloque sa lame dans un claquement métallique et le repousse contre la paroi de la grotte. Une stalactite tremble au-dessus d'eux.
2. `nicolas` : Hé ! Attention au mur ! D. vient juste de faire décorer cette grotte en « Début Sinistre » !
3. `krikri` : Alors il pourra t'envoyer la facture.

### 56. `cave_fight_1_sweep`

1. narration : Krikri esquive son coup sauvage et lui fauche les jambes. Nicolas atterrit à plat dos dans une flaque d'eau de grotte.
2. `nicolas` : Salope ! Tu m'as fauché les jambes comme une paysanne en colère ! D. ne m'avait pas dit que tu te battais aussi salement !

### 57. `cave_fight_2`

1. narration : Krikri écarte sa lame et l'attrape par la manche. Pendant un battement de cœur, les yeux de Nicolas se fixent — puis l'ombre se resserre autour de lui comme un poing.
2. `nicolas` : Finis-en... ou fuis... je ne peux plus le retenir...
3. `krikri` : Je ne me bats pas contre toi. Je me bats contre cette ombre. Tiens bon, Nicolas.

- **Choix :**
  1. « Immobiliser son bras armé sans le blesser. » → `cave_fight_2_pin`, `set_flags: ["cave_fight_pinned"]`
  2. « L'appeler par son nom et lui rappeler la maison. » → `cave_fight_2_name`, `set_flags: ["cave_fight_named"]`

### 58. `cave_fight_2_pin`

1. narration : Krikri lui tord l'épée hors de la main et bloque son bras contre la paroi. Nicolas glapit comme une oie scandalisée.
2. `nicolas` : Aïe ! C'est mon bras d'épée ! Tu sais combien de temps il a fallu pour avoir un bras d'épée aussi théâtral ?
3. `krikri` : Nicolas, je sais que tu es là-dedans. Arrête de laisser cette ombre parler à ta place.

### 59. `cave_fight_2_name`

1. narration : Krikri laisse tomber son épée et appelle son nom — vraiment, comme autrefois sur la place du marché. Nicolas se fige.
2. `nicolas` : Ne... ne dis pas mon nom comme ça. Ça donne des démangeaisons à l'ombre.
3. `krikri` : Tant mieux. Alors je le redis. Nicolas. Nicolas. Nicolas.
4. narration : Pendant un battement de cœur, la pointe de son épée s'abaisse — puis les rubans sombres se resserrent autour de lui.

### 60. `louloute_arrives`

1. narration : Le clair de lune se déverse dans la grotte tandis que Louloute surgit d'un tourbillon de lucioles, son bâton de bois frappant la pierre.
2. `louloute` : Tiens-le immobile, chevalière. L'ombre sur lui appartient à mon vieil ami, et j'attends depuis longtemps de la gronder.
3. narration : Elle trace un cercle de lumière argentée autour de Nicolas et murmure à la lune. Les rubans sombres qui l'enveloppent se brisent un à un en sifflant comme du feu mouillé.
4. `nicolas` : Krikri ? ... Pourquoi j'ai l'impression qu'un troll s'est assis sur ma tête ?
5. `krikri` : Longue histoire. Très mauvaise cuisine de taverne. Je te raconterai après avoir réglé le problème de l'ombre.
6. narration : Le sol de la grotte tremble. De l'obscurité derrière eux monte un rire pareil à une porte que l'on traîne sur la pierre.

### 61. `d_appears`

1. narration : Il entre dans la lumière des lanternes — cheveux roux comme un avertissement, visage perdu dans une ombre noire qui ne se lève jamais. D. Le créateur des trolls, la voix dans le noir.
2. `d.` : Petite sorcière de lune, chevalière qui se mêle de tout. J'étais le premier troll — la première voix à se moquer des gens depuis le noir — et j'ai créé tous les autres à mon image. J'ai transformé ton ami en marionnette, et tu te tiens encore dans ma grotte.
3. `d.` : C'est moi qui ai enlevé ton ami et tracé chaque piste à travers ce royaume pour t'attirer ici — seule, fatiguée et loin de ton pays. Une chevalière aux cheveux roux ferait un magnifique animal de compagnie.
4. `roro` : Tu as choisi le mauvais royaume, ombre trollesque ! Je vais te montrer comment un roi —
5. narration : Roro charge. D. agite un doigt sombre, et le roi glisse en arrière sur la pierre, son épée sonnant contre le mur.
6. `d.` : Les rois se brisent. Les trolls obéissent. Seul le coup vrai d'une chevalière peut m'achever, et aucune chevalière n'a jamais —
7. `krikri` : Alors tant mieux, tu n'as jamais rencontré une chevalière étrangère qui n'appartient à personne — et qui a un très mauvais mal de tête.

- **Choix (chaque choix change le sort de D.) :**
  1. « Se placer entre D. et ses amis, épée haute. » → `d_destroyed`, `set_flags: ["destroyed_d"]`
  2. « Laisser Louloute reprendre les pouvoirs de D. » → `d_redeemed`, `set_flags: ["redeemed_d"]`

### 62. `d_destroyed`

1. narration : Krikri lève son épée et se place entre D. et ses amis. La grotte devient silencieuse, à part le goutte-à-goutte de l'eau.
2. `roro` : FAIS-LE !
3. `d.` : Tu oserais me frapper ? Alors frappe vrai—
4. narration : La lame de Krikri tranche l'ombre sombre autour de lui. Les cheveux roux de D. flambent comme un avertissement ; son visage n'est jamais révélé, même quand l'ombre commence à se briser.
5. `d.` : Salope...
6. narration : Son rire s'effrite en fumée, et le dernier lambeau d'ombre se disperse en étincelles. Il ne reste qu'une vague odeur de mauvaise bière et un écho très offensé.

### 63. `d_redeemed`

1. narration : Krikri ne frappe pas. Elle laisse le clair de lune de Louloute couler au-delà de sa lame dans le noir autour de D. Louloute lève son bâton, et l'ombre se rétracte comme un chat grondé.
2. `louloute` : Ça suffit, mon vieil ami. Tu voulais du pouvoir ; je le reprends. Tout.
3. `d.` : Non — attends ! J'avais tout un discours de méchant dramatique préparé !
4. narration : Son pouvoir se vide dans le clair de lune, ne laissant qu'une fine ombre grise enroulée sur son visage — jamais révélé, même maintenant. Louloute l'attrape fermement par l'oreille.
5. `louloute` : Tu rentres dans le bois pour te racheter. On commencera par désherber mon jardin et t'excuser pour tous les trolls auxquels tu as donné à manger.
6. `d.` : Pas le jardin... tout mais pas le jardin...
7. `krikri` : Je te le laisse, Louloute. Quelque chose me dit qu'il est entre de bonnes mains.
8. narration : Louloute entraîne D. vers la forêt en le sermonnant sur la politesse. La grotte paraît déjà plus légère.

### 64. `d_defeated`

1. narration : Une fois l'emprise de D. brisée, la grotte paraît beaucoup plus petite et beaucoup moins théâtrale. Autour d'eux, les trolls restants clignent des yeux, lâchent leurs massues et se souviennent soudain qu'ils devaient garder un pont quelque part.
2. `nicolas` : Krikri. Tu es venue pour moi.
3. `krikri` : Bien sûr. Quelqu'un doit te sortir des ennuis.
4. `roro` : Le royaume est libre, les trolls au chômage, et je te dois un festin, dame Krikri.

### 65. `roro_asks_out`

1. narration : De retour à Dame Carcasse, la grande salle se remplit déjà de musique, de faisan rôti et d'un Emilien très penaud qui porte un plateau de chopes.
2. narration : Roro attrape deux bières mousseuses sur le plateau d'Emilien, en tend une à Krikri et lève l'autre avec un sourire plein d'espoir.
3. `roro` : Dame Krikri... j'ai affronté une ombre trollesque aujourd'hui et un très mauvais mal de tête, et je me sens encore nerveux de te demander ça.
4. `roro` : Accepterais-tu une promenade sur les remparts après le festin ?
5. `krikri` : Tu viens de m'aider à sauver mon meilleur ami et de me prêter une épée. Je devrais au moins y réfléchir.
6. narration : Autour d'eux, Nicolas sourit, Benoit fait semblant de ne pas écouter, et Guigui prend déjà les paris.

- **Choix :**
  1. « Oui — j'aimerais bien. » → `ending_yes`
  2. « Non — mais je serais fière de t'appeler mon ami. » → `ending_no`

### 66. `ending_yes` (fin)

- **Titre de fin :** `Fin : Une couronne et une plume rousse`

1. narration : Ce soir-là, Dame Carcasse ouvre grand ses portes. Benoit chante faux, Guigui empoche l'argenterie, et Nicolas rit à chaque plaisanterie.
2. narration : Krikri mange et boit avec tout le monde à la longue table, ses cheveux roux brillant à la lueur des torches.
3. `roro` : À la chevalière qui a brisé une ombre trollesque et qui est restée pour le festin.
4. narration : Krikri lève sa coupe et regarde Roro de l'autre côté de la table — et pour une fois, elle ne détourne pas les yeux.
5. narration : Avant la prochaine pleine lune, Dame Carcasse couronne sa première reine : Krikri, les cheveux roux brillants sous une couronne légèrement de travers, avec à ses côtés un roi qui demande encore du faisan rôti.

### 67. `ending_no` (fin)

- **Titre de fin :** `Fin : Amis du royaume`

1. narration : Ce soir-là, Dame Carcasse ouvre grand ses portes. Benoit chante faux, Guigui empoche l'argenterie, et Nicolas rit à chaque plaisanterie.
2. narration : Krikri mange et boit avec tout le monde à la longue table, ses cheveux roux brillant à la lueur des torches.
3. `krikri` : Aux amis, à la bonne chère, et aux rois qui apprennent à partager le fromage.
4. narration : Krikri lève sa coupe et regarde Roro — un ami, un roi, et un danseur vraiment épouvantable — avec un sourire chaleureux et tranquille.
